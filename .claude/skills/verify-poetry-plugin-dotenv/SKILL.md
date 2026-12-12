---
name: verify-poetry-plugin-dotenv
description: Drive poetry-plugin-dotenv end to end inside a real, isolated host Poetry and capture proof - dotenv loading before `poetry run`/any command, the `location` and `ignore` options from both TOML sections and env vars, `--directory`, and the `poetry activate` shell. Use to prove a change to the plugin works the way a user sees it, beyond `just test`, or to reproduce a reported plugin bug.
---

# Verify poetry-plugin-dotenv

The plugin has no app of its own. Users reach it only through the `poetry` CLI once the plugin is installed into Poetry: every `poetry` command loads a dotenv file into the environment first, and `poetry activate` replaces the process with a shell inside the project venv. Verification means running a real host Poetry that has this checkout installed, in a throwaway project, and observing what the child process or shell actually sees.

Everything goes through one helper, `vpd`. Bash state does not persist between calls, so start every Bash call from the repo root with:

```shell
export PATH="$PWD/.claude/skills/verify-poetry-plugin-dotenv/scripts:$PATH"
```

## Launch

```shell
just install        # once per checkout, if .venv/bin/poetry does not exist yet
vpd launch          # prints run id, sandbox, evidence dir, host Poetry version; ends with "ready"
```

- The host Poetry is the repo's own `.venv/bin/poetry`. `just install` puts the checkout in that venv as an editable install, so source edits take effect on the next `vpd run` without relaunching. A version bump in `pyproject.toml` does need `just install` again (doctor catches it)
- `vpd launch --poetry '==1.8.5' --python 3.11` instead builds a scratch host in the sandbox with that Poetry and the checkout installed editable, for the `poetry v1.5+` support claim. It needs `uv`. Prefix it with `VPD_PARALLEL=1` to run it next to a live run (see Isolation)
- The sandbox is a `mktemp -d` outside the repo. Projects live in `<sandbox>/projects/<name>`, each with its own in-project `.venv`. Poetry config, cache and data dirs, and `HOME`, all point into the sandbox
- Ready means `vpd launch` printed `ready` and `vpd doctor` printed `doctor: healthy`. There is no server: each `vpd run` is a fresh, short-lived `poetry` process
- Teardown is `vpd cleanup` (see Cleanup)

Isolation: `vpd run` and `vpd activate` start Poetry under `env -i` with a fixed allowlist, so the caller's `POETRY_PLUGIN_DOTENV_*`, `DB__*`, `VIRTUAL_ENV` and shell rc files never reach it. Pass anything the journey needs with `--env K=V`. Two runs can coexist: `VPD_PARALLEL=1 vpd launch` starts a second run without moving the current-run pointer, and every later call for it needs `VPD_RUN=<id>` in front. Never drive the user's global Poetry (`poetry self add` mutates it, and AGENTS.md's manual smoke test does exactly that) - `vpd` never touches it.

## Doctor

```shell
vpd doctor
```

Read-only. Exit `0` and `doctor: healthy` means worth driving. It checks that the sandbox exists and carries this run's marker, the host Poetry runs (and prints its version), `poetry_plugin_dotenv` imports from this checkout's `src/`, the installed metadata version matches `pyproject.toml`, `poetry list` shows the plugin's `activate` command (proof the entry point registered), and no `.env` sits in any ancestor of the sandbox (one would leak into default discovery). It also reports the checkout commit, whether `src/` has uncommitted changes, and any `POETRY_PLUGIN_DOTENV_*` in the caller's shell. Run it first, and again after anything surprising.

## Drive

```shell
vpd project base                              # copy docs/examples .env, .env.dev, .env.prod + configs/pyproject.toml
vpd project loc --config location             # configs/pyproject_location.toml
vpd project ign --config ignore               # configs/pyproject_ignore.toml
vpd project custom --config /abs/path.toml    # any pyproject file
vpd path base                                 # absolute project path, for writing extra files or -C
vpd run base --tag default-load -- run -v python probe.py
vpd run base --tag loc-env --env POETRY_PLUGIN_DOTENV_LOCATION=.env.prod -- run -v python probe.py DB__HOST
vpd run base --tag outside --from "$(vpd path base)/../.." -- -C "$(vpd path base)" run -v python "$(vpd path base)/probe.py"
vpd activate base --tag activate-bash
vpd activate base --shell /opt/homebrew/bin/fish --tag activate-fish
```

- Everything after `--` is Poetry's own argv. `--from DIR` changes the directory Poetry starts in (default: the project). When starting outside the project, pass scripts by absolute path: Poetry 1.x does not change directory for `-C`, and no version does for `-P`
- `probe.py` is verification scaffolding that `vpd project` writes into each project, because `docs/examples/main.py` stops at the first unset variable and cannot show which ones are missing. `python probe.py [NAMES...]` prints the named variables (default `DB__HOST DB__DBNAME DB__USER DB__ENGINE`) as one JSON line, with `null` for unset
- Add `-v` to the Poetry command whenever the journey asserts on the plugin. Every plugin message is logged at verbose level, so without `-v` there is no plugin output at all. The plugin lines are on stdout, Poetry's own `Found:`/`Creating virtualenv`/`Using virtualenv` lines on stderr
- The plugin's messages are the stable handles: `Loading environment variables: <path>`, `Not loading environment variables. Ignored by configuration`, `Not loading environment variables. No valid dotenv filepaths`, `Could not load environment variables. The file does not exist: <path>`
- `vpd activate` runs `poetry activate -v` in a real PTY through `expect` with `SHELL` pinned (default `/bin/bash`, `TERM=dumb`), waits for a plugin log line, types `--send CMDS` (default: `env | grep -E "^(VIRTUAL_ENV|DB__)" | sort`) between two sentinels, then `exit`. `result.txt` holds only the output between the sentinels
- For a config the example files do not cover, append TOML to the project's `pyproject.toml` with `printf ... >> "$(vpd path NAME)/pyproject.toml"`, or write a new dotenv file there. The feature files show the exact commands

## Evidence

Every `vpd run` and `vpd activate` writes a numbered slot under `.tmp/verify-poetry-plugin-dotenv/<run-id>/NN-<tag>/` in the repo (`.tmp/` is gitignored):

- `command.txt` - cwd, project, explicit `--env` values, the exact Poetry argv (and shell and sent commands for activate)
- `stdout.txt`, `stderr.txt`, `exit_code.txt` for `vpd run`
- `transcript.raw` (PTY bytes), `transcript.txt` (escape codes stripped), `result.txt` (between sentinels), `exit_code.txt` for `vpd activate`
- The run dir itself also keeps `sandbox`, `host_bin`, `host_kind`, `git_head`, `git_status` from launch

Proof standards:

- Prove the child's environment, not the log line. A `Loading environment variables: ...` line only says a file was read; the proof is the probe's JSON or the activated shell's `env` showing the expected values, including at least one interpolated value (`DB__ENGINE`)
- Pair every positive with its negative: the value present when it should load, `null` when `ignore` or a missing file says it should not
- Drive the real user path - `poetry run`, `poetry <any command>`, `poetry activate`, `pyproject.toml`, `POETRY_PLUGIN_DOTENV_*` - never `loader.load()` or `configurator.Config` from Python. That is what `just test` already covers
- Name the tag after the feature sub-feature ID so the evidence maps back to `features/`
- A journey that fails stays failed. Record the slot path and the observed output; do not loosen the assertion

## Cleanup

```shell
vpd cleanup
```

Deletes the sandbox (only if its marker matches the run - it refuses otherwise), clears the current-run pointer, and lists the evidence it kept. Nothing runs in the background: `vpd run` waits for Poetry, and `vpd activate` waits for the shell to exit; on a timeout `expect` exits and the PTY hangup ends the shell it spawned, nothing else. Run `vpd cleanup` after every failed iteration too, then `vpd launch` again. Evidence under `.tmp/verify-poetry-plugin-dotenv/` survives cleanup; delete old run dirs there by hand when no longer needed.

## Helpers

`scripts/vpd` is the only helper. `vpd help` prints the synopsis:

```text
vpd launch [--poetry SPEC] [--python VER]   start a run: sandbox + host Poetry
vpd doctor                                  read-only health check of the current run
vpd where                                   print run id, sandbox, evidence dir, host
vpd project NAME [--config default|location|ignore|FILE]
vpd path NAME                               print the absolute path of a sandbox project
vpd run NAME [--env K=V]... [--from DIR] [--tag LABEL] -- POETRY_ARGS...
vpd activate NAME [--shell PATH] [--env K=V]... [--send CMDS] [--tag LABEL] [-- POETRY_ARGS...]
vpd cleanup                                 delete the sandbox, keep the evidence
```

`vpd run` and `vpd activate` exit with the drive's exit code, so a failing command fails the Bash call.

## Stand-In Caveats

The host is a venv with Poetry and the checkout installed editable, not a user's `poetry self add poetry-plugin-dotenv` into a pipx, uv-tool or installer-managed Poetry. Entry-point discovery and runtime behavior are the same, but these stay unverified by this skill:

- Building and installing the wheel the way `poetry self add` does (packaging, `py.typed`, the `poetry.application.plugin` entry point in the built metadata)
- Any Poetry version other than the one doctor printed for the run. The default host is whatever `just install` last put in `.venv`, which drifts from `poetry.lock` until the next install; use `--poetry` for a specific version. Proven so far: 2.5.3 and 2.5.2 (repo venv), 1.8.5 and 1.5.1 (`--poetry '==1.8.5' --python 3.11`)
- Windows activation (`Activate.ps1`, `activate.bat`, the `COMSPEC` and PowerShell branches) - this harness drives POSIX shells only
- The user's own shell rc files, which the sandbox `HOME` deliberately skips. An rc that re-exports variables can mask what `activate` loaded

## Feature Map

`features/README.md` indexes one file per user-facing feature, each with the exact `vpd` commands and the observable end state. A proof of a feature covers every entry point its file lists, not just the convenient one.
