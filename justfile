default:
    @just --list

audit: audit-package audit-leaks audit-workflows

check: lint audit test

format: format-package

install: install-package

lint: lint-package

refresh: install update format check

test: test-package

update: update-package

# pipefail so a failed export cannot hand pip-audit an empty list and pass
audit-package:
    #!/usr/bin/env bash
    set -euo pipefail
    uvx --from poetry --with poetry-plugin-export poetry export --format requirements.txt --all-groups --all-extras \
      | uvx pip-audit --requirement /dev/stdin --require-hashes --disable-pip

audit-leaks:
    betterleaks git . --no-banner --redact

audit-workflows:
    zizmor .

format-package:
    poetry run ruff check --fix .
    poetry run ruff format .

install-package:
    poetry install --all-groups --all-extras

lint-package:
    poetry run ruff check .
    poetry run ty check .

test-package:
    poetry run pytest .

update-package:
    poetry update
