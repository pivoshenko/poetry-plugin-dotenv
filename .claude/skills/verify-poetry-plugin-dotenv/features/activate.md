# Activate Command

`poetry activate` is the one command the plugin adds. It loads the dotenv file with the same configuration rules as every other command, then replaces Poetry with an interactive shell (from `$SHELL`) that has the project's virtualenv activated and the dotenv values in its environment.

## Sub-Features

- `activate-bash` opens an activated bash with the dotenv values
- `activate-zsh` does the same for zsh
- `activate-fish` does the same for fish, using `activate.fish`
- `activate-location` honors `location` like other commands
- `activate-ignore` still activates the venv but loads nothing when `ignore` is set
- `activate-listed` shows up in `poetry list`

## How to Get to It (User POV)

- Run `poetry activate` (add `-v` to see what it loaded) in a project directory
- Run `poetry list` to discover it next to Poetry's own `env activate`

## Driving It with vpd

Preconditions:

- A healthy run (`vpd doctor` prints `doctor: healthy`)
- `vpd project base`, `vpd project loc --config location` and `vpd project ign --config ignore` were run
- `expect` is on `PATH` (`/usr/bin/expect` on macOS). fish and zsh steps need those shells installed; check with `command -v fish zsh`

- **Listed.** Run `vpd run base --tag activate-listed -- list`. Stdout has a line with `activate` followed by `Load environment variables from dotenv file and activate the virtual environment.`
- **Bash.** Run `vpd activate base --tag activate-bash`. Exit code `0`; transcript shows `Loading environment variables: .../base/.env` then a `bash` prompt; `result.txt` has `DB__HOST=localhost`, `DB__ENGINE=postgresql://volodymyr:super_secret_password@localhost/local_lakehouse` and `VIRTUAL_ENV=<sandbox>/projects/base/.venv`
- **Zsh.** Run `vpd activate base --shell /bin/zsh --tag activate-zsh`. Same `result.txt` values as bash
- **Fish.** Run `vpd activate loc --shell "$(command -v fish)" --tag activate-fish`. `result.txt` has `DB__HOST=dev.host` and `VIRTUAL_ENV=<sandbox>/projects/loc/.venv` - this also covers `activate-location`
- **Ignore.** Run `vpd activate ign --tag activate-ignore`. Exit code `0`; transcript has `Not loading environment variables. Ignored by configuration`; `result.txt` has `VIRTUAL_ENV=.../ign/.venv` and no `DB__` lines
- **Proof.** Each slot's `transcript.txt` shows the action (the typed line) and the shell's answer; `result.txt` is the state. Bash plus fish covers both activation-script branches

## Gotchas

- The command never returns to Poetry: it `exec`s the shell. Never drive it with `vpd run` - it would sit waiting on a shell with no terminal
- `$SHELL` decides the branch: a `fish` path uses `activate.fish` and fails with `Failed to identify the activation command.` if the venv has none. `vpd` pins `SHELL` per session; the user's own login shell is irrelevant here
- The sandbox `HOME` means no user rc files run, which keeps transcripts free of prompts and personal output but also means an rc that clobbers variables is not covered
- fish under `TERM=dumb` redraws the command line once per typed character in the transcript; the sentinels still isolate the result
- The first activate of a project creates its venv, so expect a few seconds before the shell appears
- Windows branches (`Activate.ps1`, `activate.bat`) cannot be driven here
