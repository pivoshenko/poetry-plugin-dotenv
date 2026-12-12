# Ignore Option

`ignore` switches loading off entirely, even when a `location` is set. It is read from `[tool.dotenv]`, the legacy `[tool.poetry.plugins.dotenv]`, or `POETRY_PLUGIN_DOTENV_IGNORE`, takes `y/yes/t/on/1/true` or `n/no/f/off/0/false` in any case, and the env var overrides the TOML value in either direction.

## Sub-Features

- `ignore-toml` skips loading when `[tool.dotenv] ignore = "true"`
- `ignore-legacy` skips loading when the legacy section sets `ignore = "true"`
- `ignore-env` skips loading when `POETRY_PLUGIN_DOTENV_IGNORE` is truthy
- `ignore-env-overrides-toml` loads again when the env var is falsy over a truthy TOML value
- `ignore-invalid` rejects an unknown truth value

## How to Get to It (User POV)

- Add `ignore = "true"` under `[tool.dotenv]` in `pyproject.toml`
- Add the same under `[tool.poetry.plugins.dotenv]`
- Export `POETRY_PLUGIN_DOTENV_IGNORE=yes` (or any accepted spelling) before running `poetry`

## Driving It with vpd

Preconditions:

- A healthy run (`vpd doctor` prints `doctor: healthy`)
- `vpd project base` and `vpd project ign --config ignore` were run. `ign` has `[tool.dotenv] ignore = "true"` and `location = ".env.dev"`

- **TOML section.** Run `vpd run ign --tag ignore-toml -- run -v python probe.py`. Exit code `0`; stdout has `Not loading environment variables. Ignored by configuration` and every probe value `null`
- **Legacy section.** Run `vpd project ignlegacy`, `printf '\n[tool.poetry.plugins.dotenv]\nignore = "true"\n' >> "$(vpd path ignlegacy)/pyproject.toml"`, then `vpd run ignlegacy --tag ignore-legacy -- run -v python probe.py DB__HOST`. Stdout has `Ignored by configuration` and `{"DB__HOST": null}`
- **Env var.** Run `vpd run base --tag ignore-env --env POETRY_PLUGIN_DOTENV_IGNORE=yes -- run -v python probe.py DB__HOST`. Stdout has `Ignored by configuration` and `{"DB__HOST": null}`, although `base` has a `.env`
- **Env beats TOML.** Run `vpd run ign --tag ignore-env-overrides-toml --env POETRY_PLUGIN_DOTENV_IGNORE=false -- run -v python probe.py DB__HOST`. Stdout has `Loading environment variables: .../ign/.env.dev` and `{"DB__HOST": "dev.host"}`
- **Invalid value.** Run `vpd run base --tag ignore-invalid --env POETRY_PLUGIN_DOTENV_IGNORE=maybe -- run -v python probe.py DB__HOST`. Exit code `1`; stderr shows `ValueError` and `Invalid truth value 'maybe'`, and stdout is empty - the command itself never runs
- **Proof.** `ignore-toml` and `ignore-env-overrides-toml` are the matched pair: same project, same files, `null` versus `dev.host`

## Gotchas

- `ignore` wins over `location`: `ign` names `.env.dev` and still loads nothing
- An invalid value aborts every `poetry` command in that directory, not just `run`. Users see a traceback, not a friendly message
- An unquoted TOML boolean (`ignore = true`) also switches loading off, but the documented form is the quoted string `"true"`
- Run from a subdirectory of the project, `ignore` in `pyproject.toml` is silently dropped and the nearest `.env` loads: after `mkdir -p "$(vpd path ign)/sub"`, `vpd run ign --from "$(vpd path ign)/sub" -- run -v python ../probe.py DB__HOST` shows `Loading environment variables: .../ign/.env` and `localhost` on 2.5.3
- Without `-v` an ignored load and a successful one look identical apart from the child's environment, so always assert on the probe JSON too
