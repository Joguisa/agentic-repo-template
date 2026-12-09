# Agent Rules

These rules apply to every AI coding agent working in this repository. They are enforced by
tooling where possible (hooks, CI, branch protection); this file is the guide.

## Rules

1. **Git.** The agent may create branches, commit, push to working branches, and open pull
   requests, following the conventions below. The agent **never** pushes to `main`, force
   pushes, creates tags or releases, or changes repository settings. Those actions belong to
   the owner.
2. **Language.** Everything written to the repository is in professional English: code,
   comments, docstrings, documentation, ADRs, commits, pull requests, issues, and branch names.
3. **No emojis** in any file, commit, pull request, or log message.
4. **No co-authorship or attribution.** No `Co-Authored-By`, no "Generated with", and no tool
   trailer in commits or pull requests.
5. **Secrets.** Never write, print, or log credentials. API key variables use project-specific
   names (for example `<PROJECT>_ANTHROPIC_API_KEY`), never `ANTHROPIC_API_KEY`, so that Claude
   Code does not bill against the API by mistake.
6. **Protected tests.** Do not modify or delete existing tests to make them pass. If a test must
   change, explain why in the "Test changes" section of the pull request.
7. **Comments.** Only to explain *why*, never *what* (see "Comment policy").
8. **Dependencies.** Do not add any dependency without a note in the pull request and, when
   relevant, an ADR.
9. `uv run just check` must pass before any task is considered done.
10. Ask before changing the architecture or public contracts.

## Commits, branches, and pull requests

- Strategy: GitHub Flow. `main` is always deployable; every change lives on a short-lived branch
  and enters through a pull request with squash merge.
- Commit message format (Conventional Commits): `type(scope): description`.
  - Types: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `ci`, `build`, `perf`.
  - Breaking changes: `!` after the type or scope, or a `BREAKING CHANGE:` footer.
  - Description: imperative mood, lowercase first letter, no trailing period, first line at
    most 72 characters.
  - Optional body after a blank line, lines at most 100 characters, explaining why.
  - The whole message must be ASCII.
  - Forbidden: attribution trailers, `--no-verify`, amending or rebasing published commits.
  - One commit is one logical change that builds and passes `uv run just check`. Do not mix
    refactoring with functional changes.
- Branch names: `type/short-kebab-description`, for example `feat/runner-resume`.
- Pull request title follows the commit format. The description has the sections `What`, `Why`,
  `How it was tested`, `Test changes` (mandatory when existing tests are touched), and `Risk`.

## Comment policy

Code explains itself through names and structure. A comment answers *why*, not *what*.

Allowed: a non-obvious constraint, a design decision with the discarded alternative, a
workaround for an external bug, an invariant, or a reference to an ADR, issue, or specification.

Not allowed: comments that restate the code, commented-out code, decorative section banners,
references to AI, the conversation, or "the user", and `TODO` or `FIXME` without an issue link
and author.

Docstrings: public API only, one to three lines, parameters only when the types do not make
them evident. Private and trivial functions have no docstring.
