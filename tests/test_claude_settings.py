"""Contract test: the Claude Code settings keep every guardrail the repository relies on."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = ROOT / ".claude" / "settings.json"

REQUIRED_DENY_PATTERNS = (
    "git push * main",
    "git push * main *",
    "git push *:main",
    "git push *:main *",
    "git push *refs/heads/main*",
    "git push *--force*",
    "git push -f *",
    "git push * -f",
    "git push * -f *",
    "git push * +*",
    "git push *--mirror*",
    "*--no-verify*",
    "git commit * -n",
    "git commit * -n *",
    "git tag *",
    "git push *--tags*",
    "git push *--follow-tags*",
    "git push *refs/tags/*",
    "gh release *",
    "gh pr merge *",
    "gh pr edit *",
    "gh repo edit *",
    "gh repo delete *",
    "gh api *-X *",
    "gh api *--method*",
)


@pytest.fixture(scope="module")
def settings() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(SETTINGS.read_text(encoding="utf-8"))
    return data


def test_attribution_is_disabled(settings: dict[str, Any]) -> None:
    assert settings["attribution"] == {"commit": "", "pr": "", "sessionUrl": False}
    assert "includeCoAuthoredBy" not in settings


def test_bypass_permissions_mode_is_disabled(settings: dict[str, Any]) -> None:
    assert settings["permissions"]["disableBypassPermissionsMode"] == "disable"


@pytest.mark.parametrize("tool", ["Bash", "PowerShell"])
@pytest.mark.parametrize("pattern", REQUIRED_DENY_PATTERNS)
def test_deny_rule_exists_for_each_shell_tool(
    settings: dict[str, Any], tool: str, pattern: str
) -> None:
    # A scoped Bash rule without a PowerShell twin silently disables the PowerShell tool.
    assert f"{tool}({pattern})" in settings["permissions"]["deny"]


def test_no_allow_rule_reopens_a_denied_command(settings: dict[str, Any]) -> None:
    assert settings["permissions"].get("allow", []) == []


def test_pre_tool_use_hook_guards_both_shells(settings: dict[str, Any]) -> None:
    entries = settings["hooks"]["PreToolUse"]
    guard = next(entry for entry in entries if entry["matcher"] == "Bash|PowerShell")
    (hook,) = guard["hooks"]
    assert hook["type"] == "command"
    assert hook["onFailure"] == "block"
    assert "if" not in hook, "an if filter would hide wrapped and compound commands"
    script = hook["args"][-1].replace("${CLAUDE_PROJECT_DIR}", str(ROOT))
    assert Path(script).is_file()
    assert Path(script).name == "pre_tool_use.py"
