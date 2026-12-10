# Agent workflow

How work on this repository is split across sessions and models, and how the guardrails for
agents are layered. The rules for agents are in [CLAUDE.md](../CLAUDE.md).

## Sessions

- One milestone per session. A session does not start work that belongs to the next milestone.
- Each session ends with an open pull request; the owner reviews and merges it.
- Each session leaves the documentation current: the milestone table in the README, this file,
  and any ADR the session required. The next session, possibly on a different model, starts
  from the repository alone.

## Guardrail layers

Each layer assumes the previous one can be bypassed. See ADR 0002 for the hook design and
ADR 0003 for protected tests.

| Layer | What it enforces | Blocks | Since |
|---|---|---|---|
| `CLAUDE.md` | Rules and how to work with the guardrails | No (guidance) | T0 |
| `.claude/settings.json`, permissions | Deny rules for pushes to `main`, force pushes, `--no-verify`, tags, releases, merges, PR edits, repository changes, `gh api` writes; bypass mode disabled | Yes | T1 |
| `.claude/settings.json`, attribution | No commit trailer, PR text, or session link added by Claude Code | Yes | T1 |
| `.claude/hooks/pre_tool_use.py` | Commit message, branch name, emoji in files, push targets, PR title and body, test changes justification, owner-only `gh` commands | Yes | T1 |
| Git hooks (`uv run just setup`) | Formatting, lint, spelling, emoji, commit message | Yes | T0 |
| `uv run just check` | Every gate, including branch name and test changes over `origin/main..HEAD` | Yes | T0, T1 |
| CI | The same `just check` on every pull request, with the PR body | Yes | T2 |
| Branch protection, fine-grained agent token | Server-side limits that no local layer can bypass | Yes | T2 |

### Tested behavior

Verified with Claude Code 2.1.340 on Windows 11 (Windows PowerShell 5.1 and Git Bash 5.3):

- Project settings, including hooks and permissions, are reloaded while a session runs.
- The hook runs in exec form (`command` plus `args`, no shell). `${CLAUDE_PROJECT_DIR}` is
  substituted inside `args`, and `uv` resolves to `uv.exe`.
- PreToolUse hooks run before permission rules: a command that both rules and hook reject is
  reported by the hook.
- With `onFailure: "block"`, a missing launcher blocks the call instead of letting it through.
- Deny rules are applied per tool. Each rule exists as `Bash(...)` and `PowerShell(...)`; a
  scoped Bash rule alone would silently disable the PowerShell tool.
- In headless runs (`claude -p --output-format stream-json`), denials appear as
  `permission_denied` events and in `permission_denials` of the result.
- Hook latency: about 0.5 s for a guarded `git commit` (it scans the repository for emoji), and
  0.1 to 0.2 s for unrelated commands.

### Known gaps

Permission rules match command text, and the hook parses command lines; neither is a security
boundary. Not covered locally:

- Commands hidden in script files, interpreters (`python -c`), `Start-Process`, or `find -exec`.
- Git configuration changed without a git command, for example by editing `.git/config` with a
  file tool. The hook blocks any git call that mentions `core.hooksPath` and expands aliases from
  the configuration, but it does not watch file edits.
- Repository-dependent checks (branch, emoji scan) are skipped when the target directory is not
  yet a repository at the time of the call.
- Edits made in the GitHub web interface.

The server-side layers in T2 (branch protection, required checks, a fine-grained token for the
agent) close these for `main`.

## Model selection

Change models by type of task, not in the middle of a task. Switching models inside a session
usually discards the context cache, so switch at milestone boundaries.

| Moment | Model |
|---|---|
| Plan mode and design decisions | Opus, high effort, with Fable as advisor |
| T1: hooks and guardrails (security critical) | Opus, high effort |
| T2: workflow permissions and repository setup script | Opus, high effort to design; Sonnet to implement |
| Scaffolding, scripts, tests, README | Sonnet, medium effort |
| Mechanical tasks (formatting, repetitive text) | Haiku, in subagents |
| Pull request review | A model different from the author (Opus writes, Sonnet or Fable reviews) |

Notes:

- A `reviewer` subagent that pins its own model is planned but not part of T1. When it is
  added, the field name for the model is verified against the Claude Code documentation of the
  installed version.
- Some models may apply additional safeguards to security tasks. If a model declines work on
  guardrails or CI permissions, switch to Opus. Test a model on such a task before relying on it.

## Milestone log

| Milestone | Pull request | Notes |
|---|---|---|
| T0 | feat/t0-foundation | `just` replaces `make` (ADR 0001); gitleaks deferred to T2 |
| T1 | feat/t1-agent-guardrails | Claude Code settings and hook (ADR 0002); protected tests (ADR 0003); CI enforcement of test changes arrives in T2 |
