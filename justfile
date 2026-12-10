# Run every recipe through `uv run just <recipe>` so the pinned tool versions in uv.lock are used.
# Recipes are single commands with no shell syntax, so they behave the same under sh and PowerShell.

set windows-shell := ["powershell.exe", "-NoLogo", "-NoProfile", "-Command"]

# List the available recipes.
default:
    @{{just_executable()}} --list

# Install the git hooks managed by pre-commit.
setup:
    uv run pre-commit install

# Rewrite files to the enforced format and apply safe lint fixes.
format:
    uv run ruff format .
    uv run ruff check --fix .

# Fail if any file is not formatted.
format-check:
    uv run ruff format --check .

# Lint code and spelling; complexity is reported without failing until thresholds are calibrated.
lint:
    uv run ruff check .
    uv run codespell
    uv run ruff check --select C901 --exit-zero .

# Type-check scripts and tests in strict mode.
typecheck:
    uv run mypy

# Run the test suite and record coverage for the diff report.
test:
    uv run pytest --cov --cov-report=xml --cov-report=term:skip-covered

# Report coverage of the lines changed since the base; informational until calibrated.
coverage-diff base="origin/main":
    uv run diff-cover coverage.xml --compare-branch={{base}}

# Fail if any tracked file contains emoji.
emoji:
    uv run python scripts/check_no_emoji.py

# Validate every commit message between the base ref and HEAD.
commits base="origin/main":
    uv run python scripts/check_commit_msg.py --range {{base}}..HEAD

# Fail if existing tests changed since the base unless the PR body file justifies it.
test-changes base="origin/main" body="":
    uv run python scripts/check_test_changes.py --range {{base}}..HEAD {{ if body == "" { "" } else { "--body-file " + quote(body) } }}

# Validate a pull request description file against the template.
pr-body file:
    uv run python scripts/check_pr_body.py {{quote(file)}}

# Validate the current branch name; main and detached HEAD are skipped.
branch:
    uv run python scripts/check_branch_name.py

# Fail if the installed Claude Code is older than the guardrails need; skipped when absent.
claude-version *flags:
    uv run python scripts/check_claude_version.py {{flags}}

# Verify the local toolchain the guardrails depend on, Claude Code included.
doctor:
    uv run python scripts/check_claude_version.py --require

# Apply repository settings and protection of main with the owner credential; try --dry-run first.
setup-repo *flags:
    uv run python scripts/setup_repo.py {{flags}}

# Run the python variant's own gates with its configuration and the root toolchain.
[working-directory: 'variants/python']
variant-python:
    uv run --project ../.. ruff format --check .
    uv run --project ../.. ruff check .
    uv run --project ../.. mypy
    uv run --project ../.. pytest

# Run the dotnet variant's own gates: format, analyzers as errors, tests including the
# architecture rules, vulnerable packages, and diff coverage (informational). See ADR 0009.
[working-directory: 'variants/dotnet']
variant-dotnet:
    dotnet restore --locked-mode
    dotnet format --verify-no-changes --no-restore
    dotnet build --no-restore -c Release
    uv run --project ../.. python ../../scripts/dotnet_coverage.py test -- --no-build -c Release
    uv run --project ../.. python ../../scripts/check_dotnet_vulnerable.py
    uv run --project ../.. python ../../scripts/dotnet_coverage.py diff

# Regenerate the dotnet variant's lock files after a version change in Directory.Packages.props.
[working-directory: 'variants/dotnet']
variant-dotnet-lock:
    dotnet restore --force-evaluate

# Run every blocking gate; pass the PR body file when existing tests changed.
check body="": format-check lint typecheck test emoji commits branch (test-changes "origin/main" body) variant-python variant-dotnet claude-version coverage-diff
