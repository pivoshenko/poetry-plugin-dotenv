default:
    @just --list

audit: audit-package audit-leaks audit-workflows

# pipefail so a failed export cannot hand pip-audit an empty list and pass
audit-package:
    #!/usr/bin/env bash
    set -euo pipefail
    uvx --from poetry --with poetry-plugin-export poetry export --format requirements.txt --all-groups --all-extras \
      | uvx pip-audit --requirement /dev/stdin --require-hashes --disable-pip

check: lint audit test

audit-leaks:
    betterleaks git . --no-banner --redact

audit-workflows:
    zizmor .

format: format-package

format-package:
    poetry run ruff check --fix .
    poetry run ruff format .

install: install-package

install-package:
    poetry install --all-groups --all-extras

lint: lint-package

lint-package:
    poetry run ruff check .
    poetry run ty check .

refresh: install update format check

test: test-package

test-package:
    poetry run pytest .

update: update-package

update-package:
    poetry update

