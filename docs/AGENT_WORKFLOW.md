# Agent workflow

How work on this repository is split across sessions and models. The rules for agents are in
[CLAUDE.md](../CLAUDE.md).

## Sessions

- One milestone per session. A session does not start work that belongs to the next milestone.
- Each session ends with an open pull request; the owner reviews and merges it.
- Each session leaves the documentation current: the milestone table in the README, this file,
  and any ADR the session required. The next session, possibly on a different model, starts
  from the repository alone.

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

- The `reviewer` subagent (T1) pins its model in its definition file so that it does not depend
  on the session model. The exact field name is verified against the Claude Code documentation
  of the installed version.
- Some models may apply additional safeguards to security tasks. If a model declines work in T1
  or T2, switch to Opus.

## Milestone log

| Milestone | Pull request | Notes |
|---|---|---|
| T0 | feat/t0-foundation | `just` replaces `make` (ADR 0001); gitleaks deferred to T2 |
