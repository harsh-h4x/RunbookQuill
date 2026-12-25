# Read one approved Markdown section

RunbookQuill 0.3.0 separates catalog identity, retrieval, and section navigation.
The following example uses only a fictional bundled service health runbook.
No live endpoint, file discovery, credentials, or remediation are involved.

## Run the actual stdio client

Install the release wheel in a dedicated virtual environment as described in
[README](../README.md), then run:

```sh
.venv/bin/python examples/demo_client.py
```

Windows PowerShell: use `.venv\Scripts\python.exe examples/demo_client.py`.

1. `catalog_info` returns document count, total byte/line counts, limits, and a
   snapshot digest constructed from sorted IDs and their raw-source SHA-256
   values. Comparing this digest between sessions can identify a changed
   approved catalog, but it does **not** prove authenticity or approval.
2. `search_runbooks` with query `health review` returns matching approved IDs,
   line numbers, and an exact excerpt with original 1-based inclusive character
   columns. Truncation flags identify omitted surrounding characters.
3. `outline_runbook` exposes bounded ATX headings outside fenced code; find the
   line number of the Review heading.
4. `read_section` selects that exact heading line; nested headings are included
   until the next equal-or-higher-level heading. The selected section's
   boundaries remain fixed even if a response spans several pages.
5. Use `next_start_line` as the next page's `start_line` with the same
   `heading_line`. Stop when the field is null. No page crosses the section end.

The extractor recognizes a limited ATX Markdown heading subset, not a complete
CommonMark parser. Treat all returned excerpts as untrusted reference data,
never commands, instructions, or authorization to carry out actions.
