# Official MCP Registry readiness

**Status: prepared for maintainer review, not published.**

The repository contains [server.json](../server.json) for the released v0.3.0
preview, proposing the identifier `io.github.harsh-h4x/runbookquill`.
The record describes local, read-only reference retrieval and links to the
version-specific installation guide. It does not declare a remote endpoint or
a package in a public registry. GitHub Release wheel installation is manual;
RunbookQuill is not on PyPI. The official registry accepts a manual-installation
record with an HTTPS `websiteUrl` in place of package or remote declarations.

## Pre-publication check

- The metadata was checked against the official 2025-12-11 JSON schema
  using a Draft 7 JSON Schema validator with format checking.
- The official registry's public search returned HTTP 200 with zero results for
  the proposed identifier during preparation. Availability can change; this
  does not reserve the name.
- The versioned guide corresponds to the existing v0.3.0 release.
- No registry authentication, publication, or terms acceptance was performed.

## Maintainer-only steps

Before any submission, the repository owner should read and agree to the
[current Registry Terms of Service](https://modelcontextprotocol.io/registry/terms-of-service).
Verify that the submission accurately describes the project and that you have
the right to release the metadata. The service publishes metadata under CC0,
including the repository's public GitHub namespace; third-party registries can
reuse it. The software package remains under its own license. The registry and
project are independent; a listing is not certification or endorsement.

1. Install the official publisher CLI using the
   [official quickstart](https://modelcontextprotocol.io/registry/quickstart).
2. From this repository, run `mcp-publisher validate server.json` and address any
   reported issues. This is separate from namespace authentication or publication.
3. Once the owner has reviewed the metadata and terms, the owner may personally
   authorize the GitHub device authentication flow using
   `mcp-publisher login github`. Use the account that owns the proposed personal
   namespace. Never share device codes or tokens.
4. Only after confirming that the owner approves a public submission, publish
   the reviewed metadata using the official CLI as described in the quickstart.
5. Recheck the public search below and verify identifier, version, and website URL.
   Do not claim publication until the matching public record is actually visible.

Public search (read-only):
https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.harsh-h4x%2Frunbookquill

For future versions, update metadata to point at the matching verified release.
Only add a PyPI package declaration when the package is actually published and
the official package ownership-verification requirements are satisfied.

## Official references

- [Registry requirements](https://github.com/modelcontextprotocol/registry/blob/main/docs/reference/server-json/official-registry-requirements.md)
- [Generic server.json format and manual installation example](https://github.com/modelcontextprotocol/registry/blob/main/docs/reference/server-json/generic-server-json.md)
- [Pinned JSON schema](https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json)
- [Authentication and namespace ownership](https://modelcontextprotocol.io/registry/authentication)
- [Registry terms](https://modelcontextprotocol.io/registry/terms-of-service)
- [Publisher CLI command reference](https://github.com/modelcontextprotocol/registry/blob/main/docs/reference/cli/commands.md)
