import unittest

from runbookquill import Catalog, CatalogError, Runbook


class SectionReadTests(unittest.TestCase):
    def setUp(self):
        self.catalog = Catalog.from_documents({"a.md": b"# Top\nintro\n## One\nbody\n### Child\nchild\n## Two\nlast"})

    def test_section_includes_child_but_not_peer(self):
        p = self.catalog.read_section("a", 3)
        self.assertEqual(p["section_end_line"], 6)
        self.assertEqual(p["markdown"], "## One\nbody\n### Child\nchild")
        self.assertIsNone(p["next_start_line"])

    def test_nested_section_stops_at_ancestor_or_peer(self):
        p = self.catalog.read_section("a", 5)
        self.assertEqual(p["markdown"], "### Child\nchild")
        self.assertEqual(p["section_end_line"], 6)

    def test_pages_cannot_cross_section_boundary(self):
        p = self.catalog.read_section("a", 3, max_lines=2)
        self.assertEqual(p["next_start_line"], 5)
        p = self.catalog.read_section("a", 3, start_line=5, max_lines=50)
        self.assertEqual(p["end_line"], 6)
        self.assertIsNone(p["next_start_line"])

    def test_invalid_heading_and_start(self):
        for id, heading, start, limit in [
            ("../outside", 1, None, 1), ("a", 2, None, 1),
            ("a", 3, 7, 1), ("a", 3, 2, 1),
            ("a", 3, None, 51), ("a", True, None, 1),
        ]:
            with self.assertRaises(CatalogError):
                self.catalog.read_section(id, heading, start, limit)

    def test_fenced_heading_is_not_selectable(self):
        c = Catalog.from_documents({"a.md": b"# Title\n```\n## Fake\n```\n## Real"})
        with self.assertRaises(CatalogError):
            c.read_section("a", 3)
        self.assertEqual(c.read_section("a", 5)["markdown"], "## Real")


class MetadataAndExcerptTests(unittest.TestCase):
    def test_catalog_hash_deterministic_and_sensitive_to_content(self):
        c1 = Catalog.from_documents({"a.md": b"a", "b.md": b"b"})
        c2 = Catalog.from_documents({"b.md": b"b", "a.md": b"a"})
        c3 = Catalog.from_documents({"a.md": b"changed", "b.md": b"b"})
        self.assertEqual(c1.info(), c2.info())
        self.assertNotEqual(c1.info()["snapshot_sha256"], c3.info()["snapshot_sha256"])
        self.assertEqual(c1.info()["total_bytes"], 2)
        self.assertNotIn("root", c1.info())

    def test_excerpt_centers_late_match_and_original_columns(self):
        line = "x" * 300 + " ß TRAILING needle " + "z" * 400
        c = Catalog.from_documents({"a.md": line.encode()})
        item = c.search("needle")[0]
        self.assertTrue(item["excerpt_truncated_before"])
        self.assertTrue(item["excerpt_truncated_after"])
        self.assertLessEqual(len(item["excerpt"]), 240)
        self.assertIn("needle", item["excerpt"])
        self.assertEqual(item["excerpt"], line[item["excerpt_start_column"]-1:item["excerpt_end_column"]])

    def test_excerpt_unicode_casefold(self):
        c = Catalog.from_documents({"a.md": ("x" * 280 + " Straße").encode()})
        item = c.search("STRASSE")[0]
        self.assertIn("Straße", item["excerpt"])
        self.assertTrue(item["excerpt_truncated_before"])

    def test_input_contract_rejects_wrong_bytes_type(self):
        for name, payload in (("a.md", "not bytes"), ("a.md", bytearray(b"a")), (None, b"a")):
            with self.assertRaises(CatalogError):
                Runbook.from_bytes(name, payload)

    def test_section_page_respects_byte_limit(self):
        body = "\n".join("x" * 2048 for _ in range(20))
        c = Catalog.from_documents({"a.md": ("# A\n" + body + "\n# B\nother").encode()})
        result = c.read_section("a", 1, max_lines=50)
        self.assertLessEqual(len(result["markdown"].encode("utf-8")), 16384)
        self.assertEqual(result["next_start_line"], result["end_line"] + 1)
        self.assertEqual(result["section_end_line"], 21)
        self.assertNotIn("# B", result["markdown"])

    def test_sample_configs_parse_and_are_demo_only(self):
        import json
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        for name in ("mcp-demo-config.json", "mcp-demo-config-windows.json"):
            config = json.loads((root / "examples" / name).read_text(encoding="utf-8"))
            server = config["mcpServers"]["runbookquill"]
            self.assertEqual(server["args"], [])
            self.assertIn("runbookquill", server["command"])
