# Contributing

- [Contributing](#contributing)
  - [Reporting Bugs](#reporting-bugs)
    - [How to Submit a Bug Report](#how-to-submit-a-bug-report)
  - [Suggesting Enhancements](#suggesting-enhancements)
    - [How to Submit an Enhancement](#how-to-submit-an-enhancement)
  - [Code Contributions](#code-contributions)
    - [Local Development](#local-development)
    - [Branches](#branches)
    - [Commits](#commits)
    - [Pull Requests](#pull-requests)

Thank you for taking the time to contribute.

These guidelines are intended to make contributions consistent and easy to review across repositories. They are guidance, not hard instructions, and maintainers may adapt them when needed.

## Reporting Bugs

Before creating a bug report, search existing issues to avoid duplicates.

When opening a bug report, include enough context for someone else to reproduce the issue and understand the impact.

> [!NOTE]
> If you find a closed issue that looks similar, open a new issue and link the previous one.

### How to Submit a Bug Report

Open a bug report and provide the following:

- A clear, descriptive title
- Reproduction steps (minimal and reliable if possible)
- Current behavior and expected behavior
- Relevant environment details (for example OS, runtime, browser, framework versions)
- Logs, stack traces, screenshots, or recordings when useful

If the issue is intermittent, describe how often it happens and known triggers. If the issue appeared after a change, mention the last known working version or commit if available.

## Suggesting Enhancements

Before submitting an enhancement, check whether a similar request already exists.

Enhancement requests can include new features, changes to existing behavior, usability improvements, or performance improvements.

### How to Submit an Enhancement

Open a feature request and provide the following:

- A clear problem statement
- The proposed solution
- Alternatives considered or current workarounds
- Expected impact (who benefits and how)

Concrete examples, API sketches, UI mockups, or references are helpful when relevant.

## Code Contributions

### Local Development

This project needs Python 3.15 for development (the package supports 3.11 and newer), [Poetry](https://github.com/python-poetry/poetry) to manage dependencies, [uv](https://docs.astral.sh/uv) for the `uvx` calls in `just audit-package`, [betterleaks](https://github.com/betterleaks/betterleaks) and [zizmor](https://github.com/zizmorcore/zizmor).

This project uses [`just`](https://github.com/casey/just) as its task runner. Run `just --list` for the full set; these are the ones you need day to day:

| Command                | What it does                                                                                                                                                                                                                                             |
| ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `just install`         | Runs `install-package`                                                                                                                                                                                                                                   |
| `just install-package` | Installs the project with every dependency group and extra                                                                                                                                                                                               |
| `just format`          | Runs `format-package`                                                                                                                                                                                                                                    |
| `just format-package`  | Applies [Ruff](https://docs.astral.sh/ruff) autofixes, including its pyupgrade rules, and formatting in place                                                                                                                                            |
| `just lint`            | Runs `lint-package`                                                                                                                                                                                                                                      |
| `just lint-package`    | Lints the project with Ruff and type-checks it with [ty](https://docs.astral.sh/ty)                                                                                                                                                                      |
| `just audit`           | Runs `audit-package`, `audit-leaks` and `audit-workflows`                                                                                                                                                                                                |
| `just audit-package`   | Checks the locked dependencies for known vulnerabilities: exports `poetry.lock` with [poetry-plugin-export](https://github.com/python-poetry/poetry-plugin-export) and audits it with [pip-audit](https://github.com/pypa/pip-audit), both through `uvx` |
| `just audit-leaks`     | Scans the git history for leaked secrets with betterleaks; known false positives are listed in `.betterleaksignore`, new ones take an inline `betterleaks:allow` comment                                                                                 |
| `just audit-workflows` | Audits the GitHub Actions workflows for security issues with zizmor                                                                                                                                                                                      |
| `just test`            | Runs `test-package`                                                                                                                                                                                                                                      |
| `just test-package`    | Runs the test suite with [pytest](https://github.com/pytest-dev/pytest)                                                                                                                                                                                  |
| `just check`           | Runs `lint`, `audit` then `test` in sequence                                                                                                                                                                                                             |
| `just refresh`         | Runs `install`, `update`, `format`, then `check`                                                                                                                                                                                                         |
| `just update`          | Runs `update-package`                                                                                                                                                                                                                                    |
| `just update-package`  | Upgrades locked dependencies                                                                                                                                                                                                                             |

1. Fork the repository and clone your fork locally
2. Create a branch using the naming pattern described below
3. Make your changes, then run `just check` before opening a pull request

> [!IMPORTANT]
> Behavioral code changes should include or update tests.

What CI runs, and how a release ships, are in [`docs/deployment/ci_cd.md`](docs/deployment/ci_cd.md).

### Branches

Branch names follow the pattern `<type>/<short-description>` using the same type prefixes as commits. The description should be lowercase kebab-case, brief, and specific enough to identify the change at a glance.

Examples:

```
feat/dotenv-multiline-values
fix/activate-shell-detection
docs/document-location-option
refactor/configurator-sources
```

A branch covering multiple unrelated changes should be split. One concern per branch makes review and bisect much easier.

### Commits

Use clear, focused commits with descriptive messages.

This project follows [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/).

**Format**

```
<type>(<scope>): <subject>

[optional body]
```

- **type** - one of the prefixes from the table below
- **scope** - the module, command, or area being changed (e.g. `dotenv`, `plugin`, `config`, `workflows`, `readme`); omit when the change is truly cross-cutting
- **subject** - imperative mood, lowercase, no trailing period, 72 characters or fewer
- **body** - optional; use it to explain _why_, not _what_; wrap at 72 characters

**Type prefixes**

| Prefix     | When to use                                                                                             |
| ---------- | ------------------------------------------------------------------------------------------------------- |
| `feat`     | A new feature or user-facing capability                                                                 |
| `fix`      | A bug fix that corrects incorrect behavior                                                              |
| `docs`     | Changes to documentation only (README, comments, guides)                                                |
| `refactor` | Code restructuring that does not change external behavior (renaming, extracting functions, simplifying) |
| `test`     | Adding, updating, or fixing tests without changing production code                                      |
| `chore`    | Maintenance tasks that don't affect source code or tests (dependency bumps, config tweaks, .gitignore)  |
| `ci`       | Changes to CI/CD configuration and scripts (GitHub Actions, workflows, pipelines)                       |
| `build`    | Changes to the build system or external dependencies (manifests, build scripts, justfile)               |
| `perf`     | A code change that improves performance without altering functionality                                  |
| `style`    | Formatting-only changes (whitespace, semicolons, linting) with no logic changes                         |
| `design`   | Changes to visual or UI design assets and layout                                                        |
| `revert`   | Reverts a previous commit (reference the reverted commit hash in the body)                              |
| `release`  | The version and changelog commit the Release workflow creates; never written by hand                    |

**Examples**

```
feat(plugin): load every dotenv file listed in location
fix(config): accept uppercase boolean values
refactor(dotenv): align the parser with upstream python-dotenv
docs(readme): document the ignore option
```

### Pull Requests

- Fill out the pull request template completely
- Keep the pull request focused and scoped to one change set
- Ensure tests and checks pass before requesting review
- CI must be green before a pull request is merged
- Update documentation when behavior or interfaces change
- Respond to review feedback and keep the branch up to date with the target branch

Maintainers may ask for changes, additional tests, or scope adjustments before merging.
