# Security model for AI coding agents

This repository is worked on by AI coding agents. This document states what the local
guardrails protect, what they do not, and which controls carry the weight. The layers are listed
in [AGENT_WORKFLOW.md](AGENT_WORKFLOW.md); the rules for agents are in [CLAUDE.md](../CLAUDE.md).

## Trust boundary

The local layers (permission rules, Claude Code hooks, git hooks) guide a cooperative agent and
catch mistakes. They are not a security boundary: they match command text and file paths, and
an agent with a shell can reach the same effect in ways they do not recognize. The boundary is
on the server side.

Active:

- CI on every pull request (`.github/workflows/ci.yml`). The `pr-gates` job runs the checkers
  from the base branch against the pull request as data, so weakening a checker in the same pull
  request does not help (ADR 0006). The `check` job runs `uv run just check` (ADR 0005). The
  `gitleaks` job scans every commit of every branch with a configuration the pull request
  cannot change. Dependabot pull requests skip only the branch name and description checks,
  keyed on the pull request author `dependabot[bot]` (ADR 0006).

Planned for the second part of T2, and not active yet:

- Branch protection on `main` with required status checks, so that a red check blocks the merge.
  GitHub offers it for private repositories of personal accounts only on paid plans.
- Optional code owner review (`.github/CODEOWNERS`) for `.github/`, `.claude/`, `scripts/`, and
  the build configuration.
- A fine-grained personal access token for the agent, limited to this repository and to the
  permissions it needs (contents and pull requests, read and write), so that it cannot change
  repository settings or branch protection and so that the owner reviews as a distinct identity.

Until they are, review of every pull request by the owner is the control.

## CI workflow changes

With the `pull_request` trigger, GitHub runs the workflow file from the pull request. A pull
request that edits `.github/workflows/` can disable any job, and no check can prevent that from
inside the same workflow; `pull_request_target` would, but it runs with write access and is
forbidden here. Review every change to `.github/` before merging. Code owner review makes that
review mandatory once the agent has its own identity.

## Code scanning and secret scanning

CodeQL (`.github/workflows/codeql.yml`), GitHub secret scanning, and push protection are free
for public repositories. For a private repository of a personal account they need paid GitHub
Code Security and Secret Protection licenses, which are not available on the Free or Pro plans;
the CodeQL job is skipped while the repository is private, and the `gitleaks` job is the only
secret scan.

## MCP tools

MCP servers expose tools named `mcp__<server>__<tool>`. They are outside the local guardrails:

- The PreToolUse hook matches only the `Bash` and `PowerShell` tools. A GitHub MCP server can
  create commits, push files, merge pull requests, or edit repository settings without the hook
  seeing the call.
- The deny rules in `.claude/settings.json` name `Bash(...)` and `PowerShell(...)` commands.
  They do not match MCP tools, which are governed only by `mcp__...` rules.

Mitigation: give every MCP server that can write to GitHub (or any other service) a
fine-grained token scoped on the server side to what the agent may do, and keep merge, release,
and administration rights with the owner. Deny rules such as `mcp__github__merge_pull_request`
can be added per project, but they depend on the server's tool names and are not a boundary.

## Secrets

- Never commit credentials. `.env` and `.env.*` are ignored by git; `.env.example` holds
  variable names only.
- `Read` deny rules keep `.env` and `.env.*` (except `.env.example`) out of the built-in file
  tools and the shell commands Claude Code recognizes, such as `cat`. They do not cover the
  PowerShell tool (`Get-Content`), interpreters (`python -c`), or scripts that read the file.
  Keep long-lived secrets out of the working tree where possible.
- API key variables use project-specific names (for example `<PROJECT>_ANTHROPIC_API_KEY`) so
  that Claude Code does not bill against the API by mistake.

## Reporting a vulnerability

Report suspected vulnerabilities to the repository owner privately, not in a public issue.
