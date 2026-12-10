"""Demonstration for T2 acceptance: CI must block this pull request until the test is fixed."""

from __future__ import annotations


def test_ci_blocks_a_failing_test() -> None:
    assert sum([1, 1]) == 2
