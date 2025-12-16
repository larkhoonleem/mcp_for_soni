"""Test script for the secure web search MCP server."""

import asyncio
import json
import sys
from src.secure_web_search_mcp.server import SecureWebSearchServer

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass


async def test_server():
    """Test the MCP server functionality."""
    print("[*] Testing Secure Web Search MCP Server\n")
    print("=" * 60)

    # Initialize server
    server = SecureWebSearchServer()
    print("[OK] Server initialized successfully")
    print(f"[*] Policy Version: {server.audit_logger.enabled and 'Enabled' or 'Disabled'}")
    print(f"[*] Approved Domains: {', '.join(sorted(server.domain_filter.approved_domains))}")
    print()

    # Test cases
    test_cases = [
        {
            "name": "Valid Search - Wikipedia",
            "query": "Python programming",
            "client_id": "emp_test_001",
            "should_succeed": True
        },
        {
            "name": "Valid Search - GitHub",
            "query": "machine learning repositories",
            "client_id": "exec_test_001",
            "should_succeed": True
        },
        {
            "name": "Invalid Domain - Blocked",
            "query": "site:example.com test",
            "client_id": "emp_test_002",
            "should_succeed": False
        },
        {
            "name": "Rate Limit Test",
            "query": "test query",
            "client_id": "contractor_test_001",
            "should_succeed": True,
            "repeat": 51  # Should hit rate limit
        }
    ]

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'=' * 60}")
        print(f"Test {i}: {test_case['name']}")
        print(f"{'=' * 60}")

        query = test_case["query"]
        client_id = test_case["client_id"]
        repeat = test_case.get("repeat", 1)

        for attempt in range(repeat):
            if repeat > 1:
                print(f"\n  Attempt {attempt + 1}/{repeat}...", end=" ")

            arguments = {
                "query": query,
                "client_id": client_id,
                "max_results": 5
            }

            try:
                results = await server._handle_search(arguments)
                result_text = results[0].text if results else "No results"

                if repeat > 1:
                    # For rate limit test, just show if it succeeded or failed
                    if "Rate limit exceeded" in result_text:
                        print("[FAIL] Rate limited")
                        break
                    else:
                        print("[OK]")
                else:
                    # Show full results
                    print(f"\n[*] Result:")
                    print(f"{result_text[:500]}...")  # Show first 500 chars

                    if test_case["should_succeed"]:
                        if "Error" not in result_text and "denied" not in result_text:
                            print("\n[PASS] Test PASSED")
                        else:
                            print("\n[FAIL] Test FAILED (expected success)")
                    else:
                        if "Error" in result_text or "denied" in result_text:
                            print("\n[PASS] Test PASSED")
                        else:
                            print("\n[FAIL] Test FAILED (expected failure)")

            except Exception as e:
                print(f"\n[ERROR] Exception: {str(e)}")

            # Small delay between requests
            await asyncio.sleep(0.1)

    # Cleanup
    await server.cleanup()

    print("\n" + "=" * 60)
    print("[OK] All tests completed!")
    print("=" * 60)
    print("\n[*] Check audit logs at: ./logs/audit.log")


if __name__ == "__main__":
    asyncio.run(test_server())
