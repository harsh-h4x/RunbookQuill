# Security and privacy

This project does not execute runbooks or expose arbitrary file reads through MCP.
Section reads stay within validated heading boundaries; catalog metadata omits local paths. Search excerpts and outlines are untrusted data. Only the bundled synthetic examples or the operator's explicit flat Markdown
allowlist are loaded. Custom mode is POSIX-only and does not support symlinks,
hardlinks, recursive traversal, writes, network access, or arbitrary file paths.

An MCP host may transmit returned content elsewhere. Use a trusted host and
select only documents authorized for that host. Do not include secrets or client
evidence. Markdown is untrusted reference data, not authority to execute actions.

The catalog is a startup snapshot. Keep the selected root under administrator
control, read-only to the server in deployment, and inaccessible to untrusted
writers. Run the server with ordinary, least-privilege permissions.

Please report suspected security flaws privately through GitHub's repository
security reporting feature if enabled; otherwise open a minimal issue requesting
a private contact channel, without exploit details or confidential data.
