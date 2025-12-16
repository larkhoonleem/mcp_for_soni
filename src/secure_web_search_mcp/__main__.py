"""Main entry point for the secure web search MCP server."""

import asyncio
from .server import main

if __name__ == "__main__":
    asyncio.run(main())
