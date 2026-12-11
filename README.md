<p align="center">
  <a href="https://github.com/pivoshenko/poetry-plugin-dotenv">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pivoshenko/poetry-plugin-dotenv/main/assets/preview_readme_dark.svg" />
      <img alt="poetry-plugin-dotenv - Poetry plugin that loads environment variables from a dotenv file before commands run" src="https://raw.githubusercontent.com/pivoshenko/poetry-plugin-dotenv/main/assets/preview_readme_light.svg" width="640" />
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://github.com/pivoshenko/poetry-plugin-dotenv/actions/workflows/ci.yaml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/pivoshenko/poetry-plugin-dotenv/ci.yaml?style=flat-square&logo=github&logoColor=white&label=CI&color=0a6847"></a>
  <a href="https://pypi.org/project/poetry-plugin-dotenv"><img alt="PyPI" src="https://img.shields.io/pypi/v/poetry-plugin-dotenv?style=flat-square&logo=pypi&logoColor=white&color=4856cd&label=PyPI"></a>
  <a href="https://pypi.org/project/poetry-plugin-dotenv"><img alt="Python" src="https://img.shields.io/pypi/pyversions/poetry-plugin-dotenv?style=flat-square&logo=python&logoColor=white&color=f74c00&label=Python"></a>
  <a href="https://docs.astral.sh/ruff"><img alt="Ruff" src="https://img.shields.io/badge/Style-Ruff-d7ff64?style=flat-square&logo=ruff&logoColor=black"></a>
  <a href="https://github.com/pivoshenko/poetry-plugin-dotenv/blob/main/LICENSE"><img alt="License" src="https://img.shields.io/badge/License-MIT-0a6847?style=flat-square&logo=opensourceinitiative&logoColor=white"></a>
  <a href="https://stand-with-ukraine.pp.ua"><img alt="Stand with Ukraine" src="https://img.shields.io/badge/Stand_With-Ukraine-ffd700?style=flat-square&labelColor=0057b7"></a>
</p>

## Overview

`poetry-plugin-dotenv` loads environment variables from a dotenv file into the environment before any `poetry` command runs.

It also adds new `poetry` commands:

- `poetry activate` - loads environment variables from a dotenv file and activates the virtual environment

### Features

- Fully typed, ships `py.typed`
- No runtime dependencies besides `poetry` itself
- Brings back the `activate` command, which also loads the dotenv file
- Supports templates and variable interpolation using POSIX variable expansions
- Supports `--directory` and `--project`, so the dotenv file and configuration come from the target project even when `poetry` runs from elsewhere
- Supports multiple configuration sources
- Provides configuration auto-completion and validation in IDEs like Visual Studio Code or PyCharm (via [JSON Schema Store](https://www.schemastore.org/json))
- Supports both `poetry v1.5+` and `poetry v2+`

## Installation

```bash
poetry self add poetry-plugin-dotenv@latest
```

> [!TIP]
> New releases support only Python 3.11+.
> For Python 3.8, install version `2.4.0` with
> `poetry self add poetry-plugin-dotenv@2.4.0`

## Usage and Configuration

By default, the plugin loads the `.env` file from the project directory (the current working directory, or the one given with `--directory` or `--project`) or any higher-level directories.

#### `ignore`

**Type**: `str`

**Default**: `false`

**Allowed values (as True)**: `y / yes / t / on / 1 / true`

**Allowed values (as False)**: `n / no / f / off / 0 / false`

Prevents `poetry` from loading the dotenv file.

#### `location`

**Type**: `str`

**Default**: `.env`

Path to the dotenv file, for a file with a different name or in another directory. Relative paths resolve against the project directory. To load several files, separate them with commas (`".env, .env.local"`); they load in order, so later files override earlier ones.

### Configuration Via TOML File

The plugin can read project-specific default values for its options from a `pyproject.toml` file.
By default, `poetry-plugin-dotenv` looks for a `pyproject.toml` file that includes either a `[tool.dotenv]` or `[tool.poetry.plugins.dotenv]` section.

Example `pyproject.toml`:

```toml
[tool.dotenv]
ignore = "false"
location = ".env.dev"

[tool.poetry.plugins.dotenv]
ignore = "false"
location = ".env.dev"
```

> [!WARNING]
> In upcoming poetry releases, the `[tool.poetry.plugins]` section will be deprecated. Migrate to `[tool.dotenv]`.

> [!IMPORTANT]
> Because of `poetry`'s default parser, set every option in the plugin sections as a string.

The configuration schema is part of the [JSON Schema Store](https://www.schemastore.org/json), so IDEs like Visual Studio Code and PyCharm offer auto-completion and validation for it.

<div align="center">
  <img alt="logo" src="https://raw.githubusercontent.com/pivoshenko/poetry-plugin-dotenv/main/assets/preview_schema.png">
</div>

### Configuration Via Environment Variables

`poetry-plugin-dotenv` reads these environment variables:

- `POETRY_PLUGIN_DOTENV_LOCATION`
- `POETRY_PLUGIN_DOTENV_IGNORE`

> [!IMPORTANT]
> Environment variables are always strings, so use the same string values as in `pyproject.toml`.

### Lookup Hierarchy

A `pyproject.toml` file can override default values. Environment variables override both.

## Examples

<!-- <img alt="demo" src="https://raw.githubusercontent.com/pivoshenko/poetry-plugin-dotenv/main/assets/demo.gif"> -->

Using the `activate` command:

```dotenv
# .env
DB__HOST=localhost
DB__DBNAME=local_lakehouse
DB__USER=volodymyr
DB__PASSWORD=super_secret_password
DB__ENGINE=postgresql://${DB__USER}:${DB__PASSWORD}@${DB__HOST}/${DB__DBNAME}
```

```shell
poetry activate -v
# Using virtualenv: ...
# Loading environment variables: .../.env

# Reloads shell within the environment with loaded environment variables
```

Using the `run` command:

```dotenv
# .env
DB__HOST=localhost
DB__DBNAME=local_lakehouse
DB__USER=volodymyr
DB__PASSWORD=super_secret_password
DB__ENGINE=postgresql://${DB__USER}:${DB__PASSWORD}@${DB__HOST}/${DB__DBNAME}
```

```dotenv
# .env.dev
DB__HOST=dev.host
DB__DBNAME=dev_lakehouse
DB__USER=svc_team
DB__PASSWORD=super_secret_password
DB__ENGINE=postgresql://${DB__USER}:${DB__PASSWORD}@${DB__HOST}/${DB__DBNAME}
```

```toml
# pyproject.toml
[tool.dotenv]
location = ".env.dev"
```

```python
# main.py
from __future__ import annotations

import os


if __name__ == "__main__":
    try:
        print(f"Host: {os.environ['DB__HOST']!r}")
        print(f"Name: {os.environ['DB__DBNAME']!r}")
        print(f"Username: {os.environ['DB__USER']!r}")
        print(f"Password: {os.environ['DB__PASSWORD']!r}")
        print(f"Engine: {os.environ['DB__ENGINE']!r}")

    except KeyError:
        print("Environment variables not set!")
```

```shell
poetry run -vvv python main.py
# Loading environment variables: .env
# Host: 'localhost'
# Name: 'local_lakehouse'
# Username: 'volodymyr'
# Password: 'super_secret_password'
# Engine: 'postgresql://volodymyr:super_secret_password@localhost/local_lakehouse'

# Set location section in pyproject.toml
poetry run -vvv python main.py
# Loading environment variables: .env.dev
# Host: 'dev.host'
# Name: 'dev_lakehouse'
# Username: 'svc_team'
# Password: 'super_secret_password'
# Engine: 'postgresql://svc_team:super_secret_password@dev.host/dev_lakehouse'

# Set ignore = "true" in pyproject.toml
poetry run -vvv python main.py
# Not loading environment variables. Ignored by configuration
# Environment variables not set!

export POETRY_PLUGIN_DOTENV_LOCATION=.env.dev && poetry run -vvv python main.py
# Loading environment variables: .env.dev
# Host: 'dev.host'
# Name: 'dev_lakehouse'
# Username: 'svc_team'
# Password: 'super_secret_password'
# Engine: 'postgresql://svc_team:super_secret_password@dev.host/dev_lakehouse'

export POETRY_PLUGIN_DOTENV_IGNORE=true && poetry run -vvv python main.py
# Not loading environment variables. Ignored by configuration
# Environment variables not set!
```
