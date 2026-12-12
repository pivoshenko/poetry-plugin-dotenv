# Location Option

`location` tells the plugin which dotenv file or files to load instead of discovering `.env`. It can be set in `[tool.dotenv]`, in the legacy `[tool.poetry.plugins.dotenv]`, or with `POETRY_PLUGIN_DOTENV_LOCATION`, where the env var beats `[tool.dotenv]`, which beats the legacy section.

## Sub-Features

- `location-toml` loads the file named by `[tool.dotenv] location`
- `location-legacy` loads the file named by `[tool.poetry.plugins.dotenv] location`
- `location-env` loads the file named by `POETRY_PLUGIN_DOTENV_LOCATION`
- `location-absolute` accepts an absolute path outside the project
- `location-list` loads a comma-separated list in order, later files winning
- `location-missing` reports a missing file and keeps going
- `location-precedence-toml` prefers `[tool.dotenv]` over the legacy section
- `location-precedence-env` prefers the env var over both TOML sections

## How to Get to It (User POV)

- Add `location = ".env.dev"` under `[tool.dotenv]` in `pyproject.toml`
- Add the same under `[tool.poetry.plugins.dotenv]` (older docs, deprecated by Poetry)
- Export `POETRY_PLUGIN_DOTENV_LOCATION=.env.prod` before running `poetry`
- Any of these with `".env.dev, .env.prod"` or an absolute path as the value

## Driving It with vpd

Preconditions:

- A healthy run (`vpd doctor` prints `doctor: healthy`)
- `vpd project base` and `vpd project loc --config location` were run. `loc` has `[tool.dotenv] location = ".env.dev"`

- **TOML section.** Run `vpd run loc --tag location-toml -- run -v python probe.py`. Stdout has `Loading environment variables: .../loc/.env.dev` and `"DB__HOST": "dev.host"`, `"DB__ENGINE": "postgresql://svc_team:super_secret_password@dev.host/dev_lakehouse"`
- **Legacy section.** Run `vpd project legacy`, `printf '\n[tool.poetry.plugins.dotenv]\nlocation = ".env.prod"\n' >> "$(vpd path legacy)/pyproject.toml"`, then `vpd run legacy --tag location-legacy -- run -v python probe.py DB__HOST`. Stdout has `Loading environment variables: .../legacy/.env.prod` and `{"DB__HOST": "prod.host"}`
- **Env var.** Run `vpd run base --tag location-env --env POETRY_PLUGIN_DOTENV_LOCATION=.env.prod -- run -v python probe.py`. Stdout has `.../base/.env.prod` and `"DB__HOST": "prod.host"`
- **Absolute path.** Run `vpd run base --tag location-absolute --env POETRY_PLUGIN_DOTENV_LOCATION="$(vpd path loc)/.env.dev" -- run -v python probe.py DB__HOST`. Stdout has `Loading environment variables: .../loc/.env.dev` and `{"DB__HOST": "dev.host"}`
- **Comma list.** Run `vpd run base --tag location-list --env POETRY_PLUGIN_DOTENV_LOCATION=".env.dev, .env.prod" -- run -v python probe.py DB__HOST`. Stdout has two `Loading` lines, `.env.dev` then `.env.prod`, and `{"DB__HOST": "prod.host"}`
- **Missing file.** Run `vpd run base --tag location-missing --env POETRY_PLUGIN_DOTENV_LOCATION=.env.nope -- run -v python probe.py DB__HOST`. Exit code `0`; stdout has `Could not load environment variables. The file does not exist: .../base/.env.nope` and `{"DB__HOST": null}` - it does not fall back to `.env`
- **TOML precedence.** Run `vpd project prec`, `printf '\n[tool.dotenv]\nlocation = ".env.dev"\n\n[tool.poetry.plugins.dotenv]\nlocation = ".env.prod"\n' >> "$(vpd path prec)/pyproject.toml"`, then `vpd run prec --tag location-precedence-toml -- run -v python probe.py DB__HOST`. Stdout has `{"DB__HOST": "dev.host"}`
- **Env precedence.** Run `vpd run prec --tag location-precedence-env --env POETRY_PLUGIN_DOTENV_LOCATION=.env -- run -v python probe.py DB__HOST`. Stdout has `{"DB__HOST": "localhost"}`
- **Proof.** Each slot pairs the `Loading`/`Could not load` line with the probe JSON; `location-list` and both precedence slots are the ones that distinguish ordering

## Gotchas

- Relative paths resolve against the project directory (or `-C` target), not against where `pyproject.toml` was found by walking up
- A missing file is not an error exit: Poetry still runs the command with exit `0`. Assert on the message and the `null`, not on the exit code
- Under Poetry 2 the legacy section still works but `poetry check` warns about `[tool.poetry.*]` fields in the example config; that warning is unrelated to the plugin
- The documented TOML form is a string, comma list included. An undocumented TOML array (`location = [".env.dev", ".env.prod"]`) also loads every file in order. The option names are lowercase in TOML and uppercase after `POETRY_PLUGIN_DOTENV_` in the environment
- Run from a subdirectory of the project, `location` in `pyproject.toml` is silently dropped and the nearest `.env` loads instead: after `mkdir -p "$(vpd path loc)/sub"`, `vpd run loc --from "$(vpd path loc)/sub" -- run -v python ../probe.py DB__HOST` shows `.../loc/.env` and `localhost` on 2.5.3 and 1.8.5. Drive config steps from the project directory or with `-C`
