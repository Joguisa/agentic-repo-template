"""Acceptance test: real git commits are rejected or accepted by the commit-msg hook."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from check_commit_msg import strip_git_comments
from conftest import GitRunner
from test_check_commit_msg import INVALID_MESSAGES

CHECKER = Path(__file__).resolve().parents[1] / "scripts" / "check_commit_msg.py"


@pytest.fixture
def hooked_git(git_repo: Path, git: GitRunner, tmp_path: Path) -> GitRunner:
    hooks = tmp_path / "hooks"
    hooks.mkdir()
    hook = hooks / "commit-msg"
    python = Path(sys.executable).as_posix()
    hook.write_text(
        f'#!/bin/sh\nexec "{python}" "{CHECKER.as_posix()}" "$1"\n', encoding="utf-8", newline="\n"
    )
    hook.chmod(0o755)
    # An explicit hooksPath also neutralizes any hooksPath inherited from the user's config.
    git("config", "core.hooksPath", hooks.as_posix())
    return git


def _commit(git: GitRunner, tmp_path: Path, message: str) -> tuple[int, str]:
    # Passing the message through a UTF-8 file avoids console code page conversion of arguments.
    message_file = tmp_path / "message.txt"
    message_file.write_text(message, encoding="utf-8", newline="\n")
    result = git("commit", "--allow-empty", "--cleanup=strip", "-F", str(message_file))
    return result.returncode, result.stderr.decode("utf-8", errors="replace")


def test_valid_commit_is_accepted(hooked_git: GitRunner, tmp_path: Path) -> None:
    code, stderr = _commit(hooked_git, tmp_path, "feat: add runner\n")
    assert code == 0, stderr
    log = hooked_git("log", "--format=%s").stdout.decode()
    assert log.strip() == "feat: add runner"


@pytest.mark.parametrize("message", INVALID_MESSAGES.values(), ids=INVALID_MESSAGES.keys())
def test_invalid_commit_is_rejected(hooked_git: GitRunner, tmp_path: Path, message: str) -> None:
    code, stderr = _commit(hooked_git, tmp_path, message)
    assert code != 0
    if strip_git_comments(message).strip():
        assert "commit message:" in stderr, "rejection must come from the hook, not from git"
    assert hooked_git("rev-parse", "--verify", "--quiet", "HEAD").returncode != 0
