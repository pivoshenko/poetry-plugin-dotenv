# poetry-plugin-dotenv Verification Map

This directory is the maintained source for verifying the user-facing behavior of poetry-plugin-dotenv. Read the index before driving, then use the matching feature file as the recipe. `../SKILL.md` owns launching, the `vpd` helper, evidence layout and cleanup.

## Baseline Preconditions

- Every Bash call starts from the repo root with `export PATH="$PWD/.claude/skills/verify-poetry-plugin-dotenv/scripts:$PATH"`
- A run is live: `vpd launch` printed `ready` and `vpd doctor` printed `doctor: healthy`
- Projects come from `vpd project NAME [--config ...]`, which copies `docs/examples/.env`, `.env.dev`, `.env.prod`, the chosen `docs/examples/configs/*.toml` as `pyproject.toml`, and `probe.py`
- The three example dotenv files are told apart by `DB__HOST`: `localhost` (`.env`), `dev.host` (`.env.dev`), `prod.host` (`.env.prod`)
- Never drive a run this session did not launch, and never the user's global Poetry

## Driving Conventions

- Run every Poetry invocation through `vpd run NAME --tag <sub-feature-id> -- <poetry args>` or `vpd activate NAME --tag <sub-feature-id>`
- Pass configuration env vars only with `--env K=V`. The caller's shell environment never reaches Poetry
- Put `-v` in the Poetry argv whenever the step asserts on a plugin message
- Create a fresh project per config variant instead of editing one back and forth. Project names are unique within a run
- Treat every command as literal. Keep quoted values and flags unchanged

## Proof and Skip Reporting

- Proof is the probe's JSON (`stdout.txt`) or the activated shell's `result.txt`, plus the plugin message line, plus the exit code
- Mutations of a project (appended TOML, extra dotenv files) are part of the proof: quote the command that made them
- Record the sub-feature ID and evidence slot path with every result
- Report an unreachable path with the attempted command and the unmet precondition
- Do not report a skipped entry point as verified through a different path

## Feature Entry Contract

Each feature file starts with an H1 title and one paragraph describing the user-visible behavior, then exactly four H2 sections in this order:

1. `Sub-Features` lists short IDs with one line for each behavior
2. `How to Get to It (User POV)` lists every user entry point
3. `Driving It with vpd` starts with `Preconditions:` and uses labeled bullets that pair each user action with an exact command and observable result
4. `Gotchas` lists traps that can waste or invalidate a verification run

Keep implementation details out of the map. Name only user paths, stable handles, required state, commands, and observable proof.

## Features

- [Default load](./default_load.md) covers `.env` discovery from the current or a parent directory before any Poetry command, interpolation, and the no-file case
- [Location option](./location.md) covers picking dotenv files via `[tool.dotenv]`, `[tool.poetry.plugins.dotenv]` and `POETRY_PLUGIN_DOTENV_LOCATION`: relative, absolute, comma lists, missing files, precedence
- [Ignore option](./ignore.md) covers switching loading off from each config source, the accepted truth values, env overriding TOML, and invalid values
- [Activate command](./activate.md) covers `poetry activate` loading the dotenv file and handing over an activated bash, zsh or fish shell
- [Working directory options](./directory_option.md) covers `poetry -C/--directory` and `poetry -P/--project` invoked from outside the project
