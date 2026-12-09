# agentic-repo-template

A GitHub template repository that starts personal projects with verified commit conventions,
enforced code style, proportional engineering standards, quality gates, and guardrails for
development with AI coding agents.

## Status

| Milestone | Scope | State |
|---|---|---|
| T0 | Base repository, Python variant, `justfile`, pre-commit, commit message and emoji checks | In review |
| T1 | Agent guardrails: Claude Code settings and hooks, protected tests, PR template | Planned |
| T2 | GitHub Actions CI, CodeQL, Dependabot, gitleaks, diff coverage, repository setup script | Planned |
| T3 | .NET variant and equivalent gates | Planned |
| T4 | Azure Pipelines, CI mapping, OIDC deploy module | Planned |
| T5 | Engineering levels, architecture rules, comment heuristics, optional modules, v0.1.0 | Planned |

## What is enforced today

- **Commit messages** (`scripts/check_commit_msg.py`): Conventional Commits with the types
  `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `ci`, `build`, `perf`; strict ASCII;
  header up to 72 characters with a lowercase description, no trailing period, and no common
  non-imperative first word (a denylist such as "added" or "fixes"); body lines up to 100
  characters; no `Co-Authored-By`, "Generated with", or other attribution trailers. Runs as a
  `commit-msg` hook, over a revision range, or on a pull request title.
  The hook ignores `#` comment lines and the scissors section because git may strip them after
  the hook runs; range mode (`uv run just commits`, part of `check`) validates the stored
  message verbatim, so nothing hidden there reaches a pull request unnoticed.
- **Style note**: descriptions use the imperative mood ("add runner", not "added runner"). The
  check cannot verify grammar, so beyond the denylist this is a convention left to review.
- **No emojis** (`scripts/check_no_emoji.py`): every tracked text file is scanned. Files that
  must contain emoji are listed in `[tool.check-no-emoji]` in `pyproject.toml`.
- **Code style**: `ruff` format and lint (including commented-out code, `print`, TODO format,
  and public-API docstrings), `mypy --strict`, and `codespell`.

Examples of rejected commits (output captured from the hook):

```text
$ git commit -m "feat: add runner" -m "Co-Authored-By: Someone <someone@example.com>"
commit message conventions...............................................Failed
commit message: line 3: attribution trailers and tool credits are not allowed

$ git commit -m "feature: add runner"
commit message conventions...............................................Failed
commit message: unknown type 'feature'; allowed: feat, fix, refactor, test, docs, chore, ci, build, perf
```

## Getting started

Prerequisite: [uv](https://docs.astral.sh/uv/). Everything else, including `just`, is pinned in
`uv.lock`.

```text
uv sync                 # create the environment with the pinned tools
uv run just setup       # install the pre-commit and commit-msg git hooks
uv run just check       # run every blocking gate
uv run just             # list all recipes
```

## Creating a project from this template

Today, use GitHub's "Use this template" button and follow "Getting started" in the new
repository. The generated repository still contains the template itself and the `variants/`
directory; the only variant available is Python, in `variants/python/`.

The `scripts/bootstrap` script that copies the chosen variant to the repository root and removes
the other one is not implemented yet. The specification does not assign it to a single
milestone: it needs the .NET variant (T3) to have a choice to make, and the three-step creation
flow is the acceptance criterion of T5.

## Repository layout

```text
scripts/            gate scripts (standard library only)
tests/              tests for the scripts, including real commits through the hook
variants/python/    skeleton and configuration for generated Python projects
docs/adr/           architecture decision records
docs/AGENT_WORKFLOW.md  how work is split across sessions and models
```

## Documentation

- [Agent rules](CLAUDE.md)
- [Agent workflow](docs/AGENT_WORKFLOW.md)
- [ADR 0001: task logic in a justfile and Python scripts](docs/adr/0001-task-logic-in-just-and-python-scripts.md)

## License

[MIT](LICENSE)
