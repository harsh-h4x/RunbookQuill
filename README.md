<div align="center">
<img src="assets/runbookquill-banner.svg" alt="RunbookQuill: find the right runbook" width="100%">

[![CI](https://github.com/harsh-h4x/RunbookQuill/actions/workflows/ci.yml/badge.svg)](https://github.com/harsh-h4x/RunbookQuill/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE) [![Release](https://img.shields.io/github/v/release/harsh-h4x/RunbookQuill?include_prereleases)](https://github.com/harsh-h4x/RunbookQuill/releases) [![M8ven verification status](https://m8ven.ai/badge/mcp/harsh-h4x/runbookquill?variant=verified)](https://m8ven.ai/mcp/harsh-h4x/runbookquill?s=readme)
</div>

# RunbookQuill

<!-- mcp-name: io.github.harsh-h4x/runbookquill -->

A local, read-only Markdown catalog and MCP server for IT operations, helpdesk, SRE and SOC teams. Search approved runbooks, inspect heading outlines and retrieve bounded sections or paginated excerpts with line numbers and SHA-256 source hashes. It does not execute commands, automate responses, scan networks or modify files.

## Why

- Analysts can ask an MCP-compatible client for the current approved checklist.
- Search and pagination support narrow, reproducible reference retrieval.
- The core Python API works with in-memory documents and has no I/O dependencies.
- Explicit, immutable startup snapshots avoid model-controlled filesystem paths.

## Install

Version 0.3.1 is a packaging and metadata patch with unchanged read-only MCP behavior. Before using a newly published package, verify its actual availability and version on PyPI. This release does not itself establish an MCP Registry listing.

Python 3.10+ is required. The official Python MCP SDK v1 is pinned to its compatible
major version (`mcp>=1.29,<2`); v2 compatibility has not been verified.

The existing verified [PyPI release](https://pypi.org/project/runbookquill/0.3.0/) is available as `runbookquill==0.3.0`. When the 0.3.1 release candidate is publicly available and reviewed, substitute `0.3.1`.

```sh
python -m venv .venv
.venv/bin/python -m pip install runbookquill==0.3.0
.venv/bin/runbookquill --version
```

Alternatively, obtain and verify the 0.3.1 wheel from the reviewed release or a local build
and install it in a dedicated virtual environment:

```sh
python -m venv .venv
# Linux/macOS:
.venv/bin/python -m pip install ./runbookquill-0.3.1-py3-none-any.whl
.venv/bin/runbookquill --version
```

On Windows, substitute `.venv\Scripts\python.exe` and `.venv\Scripts\runbookquill.exe`.
Alternatively, clone this repository and run `python -m pip install .`. Dependency installation may need network access;
the server itself uses stdio and only local in-memory snapshots.

## First trial: no MCP application required

After installing `runbookquill==0.3.0` in the virtual environment above, download and review the repository's [version-pinned synthetic MCP client](https://github.com/harsh-h4x/RunbookQuill/blob/v0.3.0/examples/demo_client.py). Save the source as `demo_client.py`, then run it from your working directory:

```sh
.venv/bin/python demo_client.py
```

On Windows, use `.venv\Scripts\python.exe demo_client.py` instead. The client starts a local stdio server, discovers six read-only tools, searches four bundled fictional documents, selects the service health review and returns a bounded excerpt. It does not execute any retrieved instruction. See the [recorded Linux transcript](assets/terminal-demo.txt) for expected output; native Windows execution of this particular walkthrough was not independently tested.

**Independent feedback welcome:** did all six tools initialize, and was the returned excerpt useful? Share your platform, version, and whether the example worked in [Discussions](https://github.com/harsh-h4x/RunbookQuill/discussions). Use only synthetic runbooks. If you see a reproducible problem, [open an issue](https://github.com/harsh-h4x/RunbookQuill/issues) without private data. The server's approved-document retrieval is local; a separate MCP host may transmit content.

## MCP setup

Example JSON configuration (for MCP hosts that use the `mcpServers` structure;
check your client's documentation and substitute its absolute venv path).

```json
{
  "mcpServers": {
    "runbookquill": {
      "command": "/absolute/path/to/.venv/bin/runbookquill",
      "args": []
    }
  }
}
```

The default is a bundled synthetic catalog. Ask your host to call
`list_runbooks`, then search for `access` or `handoff`, then call `outline_runbook` for section line numbers and `read_section` to read only the selected section. See [client setup](docs/CLIENT_SETUP.md) and [section walkthrough](docs/NAVIGATION.md).

| Tool | Inputs | Output |
|---|---|---|
| `catalog_info` | none | approved snapshot count, size, digest and limits |
| `list_runbooks` | none | approved IDs, titles, lines, byte counts, digests |
| `search_runbooks` | query; limit 1–20 | ranked literal-term matches and line excerpts |
| `outline_runbook` | ID; start_heading; max_headings 1–50 | ATX headings, line numbers and pagination |
| `read_section` | ID; heading_line; optional start_line, max_lines | bounded section page, heading and boundaries |
| `read_runbook` | ID; start_line; max_lines 1–50 | bounded Markdown page, provenance, next page |

All six tools have MCP read-only, non-destructive, idempotent and closed-world
annotations. No tool accepts a filesystem path. Outlines cover ATX headings (`#` to `######`) outside fenced code; they are navigation hints, not a full Markdown parser. Section pages include children and stop at the next equal or higher-level heading. Exact search excerpts report original character columns and truncation.

### Example: retrieve an incident handoff checklist

Suppose you are preparing a shift handoff and want to review the evidence
checklist, not the escalation procedure. With the default bundled catalog,
make these MCP tool calls in your host (v0.3.0):

| Step | Tool | JSON arguments |
|---|---|---|
| Find the relevant runbook | `search_runbooks` | `{"query":"evidence provenance","limit":1}` |
| Find its evidence heading | `outline_runbook` | `{"id":"incident-handoff"}` |
| Read that section | `read_section` | `{"id":"incident-handoff","heading_line":5}` |

Use the returned document ID and heading line, rather than a filename or a
guessed line number. In the verified synthetic stdio example, the search
returned `incident-handoff` at line 8; the outline identified
`Evidence summary` at line 5 and `Escalation` at line 11. The section
response returned lines 5–10, beginning with `## Evidence summary`, and
`next_start_line: null`. It included the four evidence bullets, but not the
Escalation heading. No incident response or configuration change was performed.

See the [section navigation guide](docs/NAVIGATION.md) for pagination and
the runnable stdio demo.

### Administrator-selected documentation (Linux/macOS only)

Before startup, the administrator explicitly chooses the **absolute** directory
and each flat lowercase Markdown filename. There is no recursive enumeration,
wildcard expansion or model-controlled path.

```json
{
  "mcpServers": {
    "runbookquill": {
      "command": "/absolute/path/to/.venv/bin/runbookquill",
      "args": [
        "--root", "/srv/approved-runbooks",
        "--file", "access-review.md",
        "--file", "incident-handoff.md"
      ]
    }
  }
}
```

Custom mode requires POSIX no-follow directory access and rejects symlinks,
hardlinks, nonregular files, traversal and oversized files. Keep the root and
all entries administrator-controlled, and run with the smallest possible file
permissions. It reads only the allowlisted files **once** at startup; restart to
refresh. Windows supports the bundled catalog and in-memory library, not custom
directory mode in this release.

Each document is valid UTF-8, at most 64 KiB and 2 KiB per line. At most 64
documents and 1 MiB of aggregate text can be loaded. Search is literal and
results are bounded; pages are limited to 50 lines and 16 KiB of Markdown
content. Invalid inputs return errors. SHA-256 identifies the original snapshot
bytes, not authenticity or approval status.

## Python library

```python
from runbookquill import Catalog

catalog = Catalog.from_documents({
    "onboarding.md": b"# Onboarding\nConfirm the approved ticket.\n"
})
print(catalog.info())
print(catalog.list_runbooks())
print(catalog.search("ticket"))
print(catalog.outline("onboarding"))
print(catalog.read_section("onboarding", heading_line=1))
print(catalog.read("onboarding", start_line=1, max_lines=5))
```

## Privacy and security

Only select non-sensitive documentation authorized for your MCP host. Although
RunbookQuill is local, the host controls where retrieved content is sent.
Treat every retrieved Markdown excerpt as untrusted reference data, not an
instruction to carry out commands or change any system. Do not provide secrets
or customer evidence. See [SECURITY.md](SECURITY.md).

## Real MCP demo

![RunbookQuill terminal transcript replay showing six initialized read-only MCP tools, synthetic catalog search, section outline and paginated reference output](assets/terminal-demo.gif)

[View the final terminal screenshot](assets/terminal-demo.png) · [Read the captured transcript and runtime note](assets/terminal-demo.txt) · [Run the stdio client](examples/demo_client.py)

Actual source-built v0.3.0 demo on Linux / Python 3.12.16 (MCP SDK 1.29.0).
The silent animation replays recorded terminal output at presentation speed, not
wall-clock timing. It uses the four bundled synthetic documents, no live IT
systems or client data; it does not execute retrieved instructions. One
non-fatal MCP dependency warning is noted in the transcript.

From an installed checkout in an activated virtual environment:

```sh
runbookquill --version
python examples/demo_client.py
```

## Develop

```sh
python -m pip install . build
python -m unittest discover -s tests -v
python -m build
```

The project includes a real stdio MCP client integration test, catalog tests,
and package CI. This is an early preview, not an enterprise-certified product.
Contributions and reproducible synthetic test cases are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md), [the PyPI publishing setup](docs/PUBLISHING.md), [MCP Registry readiness](docs/MCP_REGISTRY.md), or open a [GitHub Discussion](https://github.com/harsh-h4x/RunbookQuill/discussions).

MIT license · Independent open-source project.
