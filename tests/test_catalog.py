import os
import tempfile
import unittest
from pathlib import Path

from runbookquill import Catalog, CatalogError
from runbookquill.catalog import MAX_FILE_BYTES, MAX_LINE_BYTES, MAX_PAGE_BYTES


class LibraryTests(unittest.TestCase):
    def test_outline_pages_and_fences(self):
        data = b"# Top\n```md\n# Not a heading\n```\n## Actual ##\n~~~\n### Ignore\n~~~\n### Last"
        catalog = Catalog.from_documents({"a.md": data})
        first = catalog.outline("a", max_headings=2)
        self.assertEqual(first["headings"], [
            {"level": 1, "line": 1, "title": "Top"},
            {"level": 2, "line": 5, "title": "Actual"},
        ])
        self.assertEqual(first["next_start_heading"], 3)
        last = catalog.outline("a", start_heading=3)
        self.assertEqual(last["headings"], [{"level": 3, "line": 9, "title": "Last"}])
        self.assertIsNone(last["next_start_heading"])

    def test_outline_empty_and_invalid_inputs(self):
        catalog = Catalog.from_documents({"a.md": b"Plain text"})
        self.assertEqual(catalog.outline("a")["headings"], [])
        for id, start, limit in [("../outside", 1, 1), ("a", 0, 1), ("a", 2, 1), ("a", 1, 51), ("a", True, 1)]:
            with self.assertRaises(CatalogError):
                catalog.outline(id, start, limit)

    def test_outline_skips_unclosed_fence_and_bounds_title(self):
        catalog = Catalog.from_documents({"a.md": ("# " + "a" * 200 + "\n```\n# hidden").encode()})
        self.assertEqual(catalog.outline("a")["heading_count"], 1)
        self.assertEqual(len(catalog.outline("a")["headings"][0]["title"]), 120)

    def test_demo(self):
        c = Catalog.demo()
        self.assertEqual(len(c.list_runbooks()), 3)
        self.assertEqual(c.search("handoff")[0]["id"], "incident-handoff")

    def test_literal_casefold_and_determinism(self):
        c = Catalog.from_documents({"b.md": b"# Ticket\nReview ticket", "a.md": b"# Ticket\nReview ticket"})
        self.assertEqual([r["id"] for r in c.search("TICKET")], ["a", "b"])
        self.assertEqual(c.search(".*"), [])

    def test_all_terms_and_limit(self):
        c = Catalog.from_documents({"a.md": b"# Ticket\nOwner review", "b.md": b"# Review only"})
        self.assertEqual([r["id"] for r in c.search("ticket owner", 1)], ["a"])

    def test_read_pages_and_hash(self):
        c = Catalog.from_documents({"a.md": b"# A\none\ntwo\nthree"})
        p = c.read("a", 1, 2)
        self.assertEqual((p["end_line"], p["next_start_line"]), (2, 3))
        self.assertEqual(c.read("a", 3, 2)["markdown"], "two\nthree")
        self.assertEqual(c.read("a", 3, 2)["next_start_line"], None)
        self.assertEqual(p["sha256"], c.list_runbooks()[0]["sha256"])

    def test_reject_invalid_ids_and_reads(self):
        c = Catalog.demo()
        for value in ("../etc/passwd", "/tmp/x", "access-request.md", "missing"):
            with self.assertRaises(CatalogError):
                c.read(value)
        for start, length in ((0, 2), (9999, 2), (1, 51), (1, 0), (True, 1)):
            with self.assertRaises(CatalogError):
                c.read("access-request", start, length)

    def test_invalid_queries(self):
        c = Catalog.demo()
        for term in ("", " ", "a" * 201, " ".join(str(i) for i in range(13))):
            with self.assertRaises(CatalogError):
                c.search(term)
        for limit in (0, 21, True):
            with self.assertRaises(CatalogError):
                c.search("access", limit)

    def test_invalid_text_and_names(self):
        for name in ("../a.md", "nested/a.md", "/a.md", "secret.txt", "a\\b.md"):
            with self.assertRaises(CatalogError):
                Catalog.from_documents({name: b"example"})
        for payload in (b"", b" ", b"\xff", b"a\0b", b"x" * (MAX_FILE_BYTES + 1), b"x" * (MAX_LINE_BYTES + 1)):
            with self.assertRaises(CatalogError):
                Catalog.from_documents({"a.md": payload})

    def test_max_page_bytes(self):
        content = "\n".join("x" * 2048 for _ in range(24)).encode()
        p = Catalog.from_documents({"a.md": content}).read("a", 1, 50)
        self.assertLessEqual(len(p["markdown"].encode()), MAX_PAGE_BYTES)
        self.assertEqual(p["next_start_line"], p["end_line"] + 1)

    def test_aggregate_and_count(self):
        with self.assertRaises(CatalogError):
            Catalog.from_documents({f"a{i}.md": b"x" for i in range(65)})
        payload = b"\n".join([b"x" * 1023] * 64)
        with self.assertRaises(CatalogError):
            Catalog.from_documents({f"a{i}.md": payload for i in range(17)})


@unittest.skipUnless(os.name == "posix" and hasattr(os, "O_NOFOLLOW"), "POSIX-only custom mode")
class FilesystemTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()
        self.root = self.base / "approved"
        self.root.mkdir()
        (self.root / "a.md").write_text("# Approved\nOriginal", encoding="utf-8")
        (self.root / "unselected.md").write_text("Not selected", encoding="utf-8")
        (self.base / "outside.md").write_text("Outside synthetic fixture", encoding="utf-8")

    def test_only_selected_and_immutable(self):
        c = Catalog.from_directory(self.root, ["a.md"])
        self.assertEqual([r["id"] for r in c.list_runbooks()], ["a"])
        (self.root / "a.md").write_text("# Changed", encoding="utf-8")
        self.assertIn("Original", c.read("a")["markdown"])
        with self.assertRaises(CatalogError):
            c.read("unselected")

    def test_traversal_and_duplicates(self):
        for names in (["../outside.md"], ["a.md", "a.md"], [], ["x/y.md"]):
            with self.assertRaises(CatalogError):
                Catalog.from_directory(self.root, names)
        with self.assertRaises(CatalogError):
            Catalog.from_directory(self.root / ".." / "approved", ["a.md"])

    def test_file_and_root_symlinks(self):
        (self.root / "link.md").symlink_to(self.base / "outside.md")
        with self.assertRaises(CatalogError):
            Catalog.from_directory(self.root, ["link.md"])
        alias = self.base / "alias"
        alias.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(CatalogError):
            Catalog.from_directory(alias, ["a.md"])

    def test_parent_symlink(self):
        alias = self.base / "alias"
        alias.symlink_to(self.base, target_is_directory=True)
        with self.assertRaises(CatalogError):
            Catalog.from_directory(alias / "approved", ["a.md"])

    def test_hardlink_fifo_and_size(self):
        os.link(self.base / "outside.md", self.root / "hard.md")
        os.mkfifo(self.root / "fifo.md")
        (self.root / "big.md").write_bytes(b"x" * (MAX_FILE_BYTES + 1))
        for name in ("hard.md", "fifo.md", "big.md"):
            with self.assertRaises(CatalogError):
                Catalog.from_directory(self.root, [name])


if __name__ == "__main__":
    unittest.main()
