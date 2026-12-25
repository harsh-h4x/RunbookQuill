# MCP client setup

Use an MCP-compatible host that supports local stdio servers and an explicit
`mcpServers` configuration. Configuration details differ between hosts, so
consult its current documentation.

## Linux / macOS

Copy [the sample JSON](../examples/mcp-demo-config.json) and replace the
placeholder absolute executable path with your virtual environment's
`runbookquill` executable.

## Windows

Copy [the Windows sample JSON](../examples/mcp-demo-config-windows.json), replacing
the fictional user and directory names with your own path. JSON requires
backslashes to be escaped. Start with empty args; Windows supports the bundled
synthetic catalog and in-memory library only in this release.

After copying the sample into the location prescribed by your host, restart or
reload its MCP configuration. Confirm that tools are listed with the read-only
annotation, and call `catalog_info`: the bundled catalog includes four
fictional documents. Read only a selected section through `outline_runbook` and
`read_section`. See [the real stdio walkthrough](NAVIGATION.md).

Never select private runbooks unless their content is approved for the MCP host.
The server is local; the host may choose to send returned data to other services.
