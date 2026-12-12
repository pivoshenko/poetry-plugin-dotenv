# Working Directory Options

Users often run Poetry from outside the project with `poetry -C <dir>` (`--directory`) or, on Poetry 2, `poetry -P <dir>` (`--project`). The README advertises `--directory` support: the plugin should read `pyproject.toml` and find the dotenv file relative to the target directory, not the shell's current directory.

## Sub-Features

- `directory-default` loads the target project's `.env` when invoked with `-C` from outside
- `directory-location` reads `location` from the target project's `pyproject.toml` with `-C`
- `directory-relative` does the same when `-C` is given as a relative path
- `project-option` loads the target project's dotenv file when invoked with `-P` from outside

## How to Get to It (User POV)

- Run `poetry -C path/to/project run <cmd>` or `poetry --directory path/to/project ...` from any directory
- Run `poetry -P path/to/project run <cmd>` or `poetry --project path/to/project ...` (Poetry 2 only)

## Driving It with vpd

Preconditions:

- A healthy run (`vpd doctor` prints `doctor: healthy`)
- `vpd project base` and `vpd project loc --config location` were run
- The sandbox root (the parent of `projects/`) has no `.env`, which doctor's ancestor check plus `vpd launch` guarantee

- **-C, default discovery.** Run `vpd run base --tag directory-default --from "$(vpd path base)/../.." -- -C "$(vpd path base)" run -v python "$(vpd path base)/probe.py" DB__HOST`. Stdout has `Loading environment variables: .../base/.env` and `{"DB__HOST": "localhost"}`
- **-C, configured location.** Run `vpd run loc --tag directory-location --from "$(vpd path loc)/../.." -- -C "$(vpd path loc)" run -v python "$(vpd path loc)/probe.py" DB__HOST`. Stdout has `Loading environment variables: .../loc/.env.dev` and `{"DB__HOST": "dev.host"}`
- **-P.** Run `vpd run loc --tag project-option --from "$(vpd path loc)/../.." -- -P "$(vpd path loc)" run -v python "$(vpd path loc)/probe.py" DB__HOST`. Stdout has `Loading environment variables: .../loc/.env.dev` and `{"DB__HOST": "dev.host"}`
- **Relative -C.** Run `vpd run loc --tag directory-relative --from "$(vpd path loc)/.." -- -C loc run -v python "$(vpd path loc)/probe.py" DB__HOST`. Stdout has `Loading environment variables: .../loc/.env.dev` and `{"DB__HOST": "dev.host"}`, not `.../loc/.env`
- **Proof.** Each slot's `command.txt` shows the outside `cwd` next to the target path, and stdout shows which file loaded

## Gotchas

- Poetry 2 changes into `-C` before the plugin runs and Poetry 1 does not, and only Poetry 2 has `-P`. These steps behave differently per Poetry version by construction, so run them on every host under test: `-C` steps on 1.5.1, 1.8.5 (`vpd launch --poetry '==1.8.5' --python 3.11`) and the repo venv's 2.x, `-P` on 2.x only
- Before the fix that resolves the project directory once for every command, `-P` loaded nothing, `-C` default discovery loaded nothing on 1.8.5, and relative `-C` on 2.5.2 silently loaded `.env` instead of the configured file. A regression shows up as one of those three outputs
- On Poetry 1.x the relative `-C` step logs the path as given, `Loading environment variables: loc/.env.dev`, not an absolute one
- Not every Poetry version changes directory for `-C`, and none does for `-P`, so a relative script path can resolve against the shell's directory. Every step passes the probe by absolute path so a failure is about the plugin, not the probe
