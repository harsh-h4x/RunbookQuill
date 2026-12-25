import asyncio
import sys
import unittest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class ProtocolTest(unittest.TestCase):
    def test_real_stdio_mcp_roundtrip(self):
        async def exercise():
            params = StdioServerParameters(command=sys.executable, args=["-m", "runbookquill.server"])
            async with stdio_client(params) as (reader, writer):
                async with ClientSession(reader, writer) as session:
                    await session.initialize()
                    tools = (await session.list_tools()).tools
                    self.assertEqual({t.name for t in tools}, {"list_runbooks", "search_runbooks", "read_runbook", "outline_runbook", "catalog_info", "read_section"})
                    for tool in tools:
                        self.assertTrue(tool.annotations.readOnlyHint)
                        self.assertFalse(tool.annotations.destructiveHint)
                        self.assertFalse(tool.annotations.openWorldHint)
                    listed = await session.call_tool("list_runbooks", {})
                    self.assertFalse(listed.isError)
                    self.assertEqual(len(listed.structuredContent["runbooks"]), 4)
                    match = await session.call_tool("search_runbooks", {"query": "handoff"})
                    self.assertFalse(match.isError)
                    self.assertEqual(match.structuredContent["matches"][0]["id"], "incident-handoff")
                    page = await session.call_tool("read_runbook", {"id": "incident-handoff", "max_lines": 2})
                    self.assertFalse(page.isError)
                    self.assertEqual(page.structuredContent["next_start_line"], 3)
                    outline = await session.call_tool("outline_runbook", {"id": "incident-handoff", "max_headings": 1})
                    self.assertFalse(outline.isError)
                    self.assertEqual(outline.structuredContent["headings"][0]["line"], 1)
                    self.assertEqual(outline.structuredContent["next_start_heading"], 2)
                    info = await session.call_tool("catalog_info", {})
                    self.assertFalse(info.isError)
                    self.assertEqual(info.structuredContent["document_count"], 4)
                    self.assertEqual(len(info.structuredContent["snapshot_sha256"]), 64)
                    selected = await session.call_tool("read_section", {"id": "incident-handoff", "heading_line": 1, "max_lines": 2})
                    self.assertFalse(selected.isError)
                    self.assertEqual(selected.structuredContent["section_start_line"], 1)
                    self.assertEqual(selected.structuredContent["next_start_line"], 3)
                    invalid_section = await session.call_tool("read_section", {"id": "../outside", "heading_line": 1})
                    self.assertTrue(invalid_section.isError)
                    invalid_outline = await session.call_tool("outline_runbook", {"id": "../outside"})
                    self.assertTrue(invalid_outline.isError)
                    bad = await session.call_tool("read_runbook", {"id": "../outside"})
                    self.assertTrue(bad.isError)
        asyncio.run(asyncio.wait_for(exercise(), timeout=30))

    def test_custom_catalog_is_fixed_at_startup(self):
        import os
        import tempfile
        from pathlib import Path
        if os.name != "posix" or not hasattr(os, "O_NOFOLLOW"):
            self.skipTest("POSIX custom directory mode")
        async def exercise():
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp).resolve()
                (root / "approved.md").write_text("# Approved\nSynthetic checklist", encoding="utf-8")
                (root / "unselected.md").write_text("# Unselected", encoding="utf-8")
                params = StdioServerParameters(command=sys.executable, args=[
                    "-m", "runbookquill.server", "--root", str(root), "--file", "approved.md"
                ])
                async with stdio_client(params) as (reader, writer):
                    async with ClientSession(reader, writer) as session:
                        await session.initialize()
                        listed = await session.call_tool("list_runbooks", {})
                        self.assertEqual([item["id"] for item in listed.structuredContent["runbooks"]], ["approved"])
                        (root / "approved.md").write_text("# Updated", encoding="utf-8")
                        page = await session.call_tool("read_runbook", {"id": "approved"})
                        self.assertIn("Synthetic checklist", page.structuredContent["markdown"])
                        rejected = await session.call_tool("read_runbook", {"id": "unselected"})
                        self.assertTrue(rejected.isError)
        asyncio.run(asyncio.wait_for(exercise(), timeout=30))
