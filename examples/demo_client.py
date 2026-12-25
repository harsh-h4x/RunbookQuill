"""Exercise a real stdio MCP server using only its bundled synthetic catalog."""
from __future__ import annotations

import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main() -> None:
    params = StdioServerParameters(command=sys.executable, args=["-m", "runbookquill.server"])
    async with stdio_client(params) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            print("MCP initialized; read-only tools:", len(tools))
            info = (await session.call_tool("catalog_info", {})).structuredContent
            print("Catalog:", info["document_count"], "synthetic documents")
            print("Snapshot SHA-256:", info["snapshot_sha256"])
            matches = (await session.call_tool("search_runbooks", {"query": "health review"})).structuredContent["matches"]
            selected = matches[0]["id"]
            print("Search 'health review':", selected)
            outline = (await session.call_tool("outline_runbook", {"id": selected})).structuredContent
            print("Outline:")
            for heading in outline["headings"]:
                print(f"  line {heading['line']}: {'#' * heading['level']} {heading['title']}")
            sec = next(h for h in outline["headings"] if h["title"] == "Review")
            page = (await session.call_tool("read_section", {"id": selected, "heading_line": sec["line"], "max_lines": 4})).structuredContent
            print(f"Section lines {page['section_start_line']}–{page['section_end_line']}; page {page['start_line']}–{page['end_line']}")
            print(page["markdown"])
            print("Next page:", page["next_start_line"])
            print(page["notice"])


if __name__ == "__main__":
    asyncio.run(main())
