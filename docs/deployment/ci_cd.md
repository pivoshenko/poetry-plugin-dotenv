# CI/CD

This file owns the GitHub Actions workflows: what CI checks on each change, and how a release is tagged, published to [PyPI](https://pypi.org) and given its changelog. The local commands those workflows run, and the pull request gate, are in [`CONTRIBUTING.md`](../../CONTRIBUTING.md).

## Workflows

Workflows live in `.github/workflows`:

| Workflow | Trigger | What it does |
| --- | --- | --- |
| CI | Push to `main`, pull requests, `workflow_dispatch` | Four jobs on `ubuntu-26.04-arm`: `ci-package` sets up [`just`](https://github.com/casey/just), Python 3.15, [Poetry](https://github.com/python-poetry/poetry) and [uv](https://docs.astral.sh/uv), then installs the project, lints it and runs `just audit-package`; `test-package` is a matrix over Python 3.11, 3.12, 3.13, 3.14 and 3.15 that sets up just, that Python and Poetry, selects it with `poetry env use`, installs the project and runs the test suite; `ci-leaks` checks out the full history, installs just and the pinned [betterleaks](https://github.com/betterleaks/betterleaks) release, verifies its SHA-256 and runs `just audit-leaks`; `ci-workflows` audits the workflows with [zizmor](https://github.com/zizmorcore/zizmor). The first two go through the `*-package` recipes |
| Release | `workflow_dispatch` (optional `version` input) | Three chained jobs, all on `ubuntu-26.04-arm`: `tag` resolves the next version from the `version` input (must be `MAJOR.MINOR.PATCH`) or from the commit history via [git-cliff](https://github.com/orhun/git-cliff), bumps the version in `pyproject.toml`, regenerates `CHANGELOG.md`, then commits and pushes `main` with the new tag and uploads the release notes as the `notes` artifact; `release` (needs `tag`) publishes the GitHub Release with those notes as its body; `publish-pypi` (needs `tag` and `release`) builds the package and uploads it to PyPI with OIDC trusted publishing |
