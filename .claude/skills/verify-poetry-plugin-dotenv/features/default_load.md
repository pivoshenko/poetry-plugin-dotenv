# Default Load

With no configuration, every `poetry` command first finds a `.env` file in the current directory or the nearest parent that has one, and loads it into the environment, so `poetry run` children see its values with `${VAR}` references already expanded.

## Sub-Features

- `default-load` loads `.env` from the current directory before `poetry run`
- `default-quiet` loads silently when `-v` is absent
- `default-any-command` loads before commands other than `run`, such as `poetry check`
- `default-walk-up` finds `.env` in a parent directory when the current one has none
- `default-interpolation` expands `${DB__USER}`-style references inside the file
- `default-overrides-shell` replaces a value the caller's environment already set
- `default-no-file` warns and loads nothing when no `.env` exists up to `/`

## How to Get to It (User POV)

- Put a `.env` next to `pyproject.toml` and run any `poetry` command, typically `poetry run <cmd>`
- Run `poetry` from a subdirectory of the project
- Add `-v` (or `-vv`, `-vvv`) to see what the plugin did

## Driving It with vpd

Preconditions:

- A healthy run (`vpd doctor` prints `doctor: healthy`)
- `vpd project base` was run, so `base` has `.env` (`DB__HOST=localhost`) and the no-option `configs/pyproject.toml`

- **Load on run.** Run a child process. Run `vpd run base --tag default-load -- run -v python probe.py`. Exit code `0`; stdout has `Loading environment variables: <sandbox>/projects/base/.env` and the JSON `"DB__HOST": "localhost"`, `"DB__USER": "volodymyr"`
- **Interpolation.** Read the same JSON. `"DB__ENGINE": "postgresql://volodymyr:super_secret_password@localhost/local_lakehouse"` - every `${...}` in `.env` is expanded
- **Quiet without -v.** Run `vpd run base --tag default-quiet -- run python probe.py`. Exit code `0`; stdout is only the JSON line (same values), no `Loading` line
- **Other commands.** Run `vpd run base --tag default-any-command -- -v check`. Exit code `0`; stdout has the `Loading environment variables: .../base/.env` line
- **Walk up.** Run from two levels below the project. Run `mkdir -p "$(vpd path base)/sub/deeper"` then `vpd run base --tag default-walk-up --from "$(vpd path base)/sub/deeper" -- run -v python ../../probe.py DB__HOST`. Stdout has `Loading environment variables: .../base/.env` and `{"DB__HOST": "localhost"}`
- **Overrides the caller.** Run `vpd run base --tag default-overrides-shell --env DB__USER=caller -- run -v python probe.py DB__USER`. Stdout has `{"DB__USER": "volodymyr"}`, not `caller`
- **No file.** Run `vpd project nodot`, `rm "$(vpd path nodot)/.env"`, then `vpd run nodot --tag default-no-file -- run -v python probe.py DB__HOST`. Exit code `0`; stdout has `Not loading environment variables. No valid dotenv filepaths` and `{"DB__HOST": null}`
- **Proof.** The slots `default-load`, `default-walk-up` and `default-no-file` together show a positive, a parent-directory positive and a negative, each with the probe JSON

## Gotchas

- The first drive of a project prints `Creating virtualenv` on stderr and takes a few seconds; that is Poetry, not the plugin
- `poetry check` on the example config prints `[tool.poetry.*] is deprecated` warnings on stderr under Poetry 2. They are about the example `pyproject.toml`, not the plugin
- The walk-up does not stop at the project root: it continues to `/`. Doctor guards against an ancestor `.env` of the sandbox; outside the sandbox (the user's real projects) a stray `~/.env` would load
- Values from `.env` override variables already in the environment, so a positive cannot be faked by the caller, but a test that sets a `DB__*` var expecting it to win will fail by design
- Empty values (`KEY=`) are not exported at all, so the probe shows `null` for them, not `""`
