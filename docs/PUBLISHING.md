# PyPI publishing (maintainer setup)

RunbookQuill's wheel and source archive are released through GitHub Releases.
PyPI publication is not activated. Do not assume the package is available there.

The manual `publish-pypi.yml` workflow supports official PyPI Trusted Publishing
without a long-lived API token. It is never triggered by a normal push.

A verified PyPI project owner or maintainer must:
1. Confirm the package name is available or owned by the authorized account.
2. In PyPI's Publishing settings, configure a pending publisher (new project) or
   an existing trusted publisher with owner `harsh-h4x`, repository
   `RunbookQuill`, workflow `publish-pypi.yml`, environment `pypi`.
3. In GitHub, configure the `pypi` environment with appropriate protection, and
   select a reviewed release tag for the manually dispatched workflow.
4. Review the tag and artifact validation before approving the publish job.

Official guidance: https://docs.pypi.org/trusted-publishers/adding-a-publisher/
and https://packaging.python.org/en/latest/guides/publishing-package-distribution-releases-using-github-actions-ci-cd-workflows/.

Do not paste PyPI tokens into issues, source files, or chats. This repository does
not contain registry credentials. Registry setup and ownership remain pending
until verified by the maintainer.
