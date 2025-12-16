"""Main MCP server implementation for secure web search."""

import asyncio
from typing import Any, Optional
from mcp.server import Server
from mcp.types import Tool, TextContent, ImageContent, EmbeddedResource
from pydantic import BaseModel, Field

from .config import settings
from .rate_limiter import RateLimiter
from .audit_logger import AuditLogger
from .domain_filter import DomainFilter
from .content_sanitizer import ContentSanitizer
from .search_client import SearchClient


class SecureWebSearchServer:
    """MCP server for secure web search with comprehensive security controls."""

    def __init__(self):
        """Initialize the secure web search server."""
        # Initialize components
        self.rate_limiter = RateLimiter()
        self.audit_logger = AuditLogger(
            log_path=settings.audit_log_path,
            enabled=settings.enable_audit_logging
        )
        self.domain_filter = DomainFilter(settings.approved_domains_set)
        self.content_sanitizer = ContentSanitizer()
        self.search_client = SearchClient(
            api_key=settings.search_api_key,
            api_url=settings.search_api_url
        )

        # Create MCP server
        self.server = Server("secure-web-search")

        # Register handlers
        self._register_handlers()

    def _register_handlers(self):
        """Register MCP protocol handlers."""

        @self.server.list_tools()
        async def list_tools() -> list[Tool]:
            """List available tools."""
            return [
                Tool(
                    name="secure_web_search",
                    description=(
                        "Perform a secure web search with domain filtering, rate limiting, "
                        "and audit logging. Only searches approved domains: "
                        f"{', '.join(sorted(settings.approved_domains_set))}. "
                        "Results are sanitized to remove potentially harmful content."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Search query string"
                            },
                            "client_id": {
                                "type": "string",
                                "description": (
                                    "Client identifier for rate limiting and audit trail. "
                                    "Format: 'exec_*' (executive), 'emp_*' (employee), "
                                    "'contractor_*' (contractor)"
                                )
                            },
                            "max_results": {
                                "type": "integer",
                                "description": "Maximum number of results (default: 10, max: 50)",
                                "default": 10,
                                "minimum": 1,
                                "maximum": 50
                            }
                        },
                        "required": ["query", "client_id"]
                    }
                )
            ]

        @self.server.call_tool()
        async def call_tool(name: str, arguments: Any) -> list[TextContent]:
            """Handle tool calls."""
            if name != "secure_web_search":
                error_msg = f"Unknown tool: {name}"
                self.audit_logger.log_error("unknown", "", error_msg, settings.policy_version)
                return [TextContent(type="text", text=f"Error: {error_msg}")]

            return await self._handle_search(arguments)

    async def _handle_search(self, arguments: dict) -> list[TextContent]:
        """
        Handle secure web search request.

        Args:
            arguments: Tool arguments containing query, client_id, and optional max_results

        Returns:
            List of text content with search results or error message
        """
        # Extract and validate arguments
        query = arguments.get("query", "").strip()
        client_id = arguments.get("client_id", "unknown").strip()
        max_results = min(arguments.get("max_results", 10), 50)

        if not query:
            error_msg = "Query parameter is required"
            self.audit_logger.log_error(client_id, query, error_msg, settings.policy_version)
            return [TextContent(type="text", text=f"Error: {error_msg}")]

        if not client_id or client_id == "unknown":
            error_msg = "Valid client_id is required"
            self.audit_logger.log_error(client_id, query, error_msg, settings.policy_version)
            return [TextContent(type="text", text=f"Error: {error_msg}")]

        # 1. Rate Limiting Check
        rate_limit = settings.get_rate_limit(client_id)
        if not self.rate_limiter.is_allowed(client_id, rate_limit):
            self.audit_logger.log_rate_limit(client_id, query, rate_limit, settings.policy_version)
            remaining = self.rate_limiter.get_remaining(client_id, rate_limit)
            return [TextContent(
                type="text",
                text=f"Rate limit exceeded. You are limited to {rate_limit} requests per minute. "
                     f"Please try again later."
            )]

        # 2. Domain Filtering - Validate query doesn't target unapproved domains
        is_valid, blocked_domain = self.domain_filter.validate_query_domains(query)
        if not is_valid:
            self.audit_logger.log_domain_violation(
                client_id, query, blocked_domain, settings.policy_version
            )
            return [TextContent(
                type="text",
                text=f"Access denied: Domain '{blocked_domain}' is not in the approved list. "
                     f"Approved domains: {', '.join(sorted(settings.approved_domains_set))}"
            )]

        # 3. Perform Search
        try:
            results = await self.search_client.search(query, max_results=max_results)

            # 4. Filter results by approved domains
            filtered_results = self.domain_filter.filter_results(results, url_key="url")

            # 5. Sanitize content
            sanitized_results = self.content_sanitizer.sanitize_results(filtered_results)

            # 6. Log successful search
            self.audit_logger.log_search(
                client_id=client_id,
                query=query,
                status="success",
                results_count=len(sanitized_results),
                policy_version=settings.policy_version,
                additional_data={
                    "original_count": len(results),
                    "filtered_count": len(filtered_results),
                    "rate_limit": rate_limit
                }
            )

            # 7. Format response
            if not sanitized_results:
                return [TextContent(
                    type="text",
                    text=f"No results found on approved domains for query: '{query}'\n\n"
                         f"Approved domains: {', '.join(sorted(settings.approved_domains_set))}"
                )]

            response_text = f"Search results for '{query}' ({len(sanitized_results)} results):\n\n"

            for i, result in enumerate(sanitized_results, 1):
                title = result.get("title", "No title")
                url = result.get("url", "")
                snippet = result.get("snippet", "No description")

                response_text += f"{i}. {title}\n"
                response_text += f"   URL: {url}\n"
                response_text += f"   {snippet}\n\n"

            response_text += f"\n---\nResults filtered to approved domains only.\n"
            response_text += f"Policy version: {settings.policy_version}"

            return [TextContent(type="text", text=response_text)]

        except Exception as e:
            error_msg = f"Search error: {str(e)}"
            self.audit_logger.log_error(client_id, query, error_msg, settings.policy_version)
            return [TextContent(
                type="text",
                text=f"Search temporarily unavailable. Please try again later.\n"
                     f"(Error has been logged for investigation)"
            )]

    async def run(self):
        """Run the MCP server."""
        from mcp.server.stdio import stdio_server

        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )

    async def cleanup(self):
        """Cleanup resources."""
        await self.search_client.close()


async def main():
    """Main entry point."""
    server = SecureWebSearchServer()
    try:
        await server.run()
    finally:
        await server.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
