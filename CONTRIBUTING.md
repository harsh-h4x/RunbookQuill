# Contributing to RunbookQuill

Thank you for helping make documentation easier to navigate. Start with a small
issue or Discussion; explain the user problem and proposed behavior.

1. Fork and create a feature branch.
2. Create a virtual environment and install the project: `python -m pip install . build`.
3. Run `python -m unittest discover -s tests -v` and `python -m build`.
4. Open a pull request with a synthetic reproduction, tests, and limitations.

Keep the server read-only. Never add command execution, scanning, remote file
retrieval, broad filesystem discovery, or secret collection. Use only fictional
or public, authorized examples. Do not attach customer runbooks or credentials.
Windows custom-directory support needs a deliberate safe implementation, not a
fallback that bypasses no-follow checks.

For vulnerabilities, see [SECURITY.md](SECURITY.md). For package publishing, see
[docs/PUBLISHING.md](docs/PUBLISHING.md).
