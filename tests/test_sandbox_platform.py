"""Specification tests: the machine check runs sandboxed on macOS and on Linux (draft).

macOS uses sandbox-exec with sandbox.sb (unchanged). Linux, and with it the
GitHub Actions runner, uses bubblewrap (bwrap) with the same rules: no network,
writes only to the workspace and the temp folder, nothing readable in the home
folder except the project. The escape tests in test_check.py must pass under
both. Without a usable sandbox, check() stays red and runs nothing.
"""

import sys
from pathlib import Path

import pytest

import runner


def test_macos_uses_sandbox_exec(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "platform", "darwin")
    prefix = runner.sandbox_prefix(tmp_path)
    assert prefix[0] == "sandbox-exec"
    assert str(runner.ROOT / "sandbox.sb") in prefix


def test_linux_uses_bwrap_without_network(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "platform", "linux")
    prefix = runner.sandbox_prefix(tmp_path)
    assert prefix[0] == "bwrap"
    assert "--unshare-net" in prefix
    assert "--die-with-parent" in prefix
    # The workspace is the only project path mounted writable.
    writable = [prefix[i + 1] for i, arg in enumerate(prefix) if arg == "--bind"]
    assert str(tmp_path.resolve()) in writable
    assert str(runner.ROOT) not in writable


def test_linux_hides_home_but_keeps_project(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "platform", "linux")
    prefix = runner.sandbox_prefix(tmp_path)
    home = str(Path.home().resolve())
    assert "--tmpfs" in prefix and home in prefix
    # The project is mounted read-only after the home folder is hidden.
    assert prefix.index(home) < prefix.index(str(runner.ROOT))


def test_other_platforms_are_refused(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "platform", "win32")
    with pytest.raises(RuntimeError):
        runner.sandbox_prefix(tmp_path)


def test_sandbox_available_never_raises_when_tool_missing(monkeypatch):
    monkeypatch.setenv("PATH", "")
    assert runner.sandbox_available() is False


def test_check_without_sandbox_is_red_and_names_tool(monkeypatch, tmp_path):
    monkeypatch.setattr(runner, "sandbox_available", lambda: False)
    task = {"target_file": "mod.py", "tests_file": "test_mod.py", "tests": "def test_x():\n    pass\n"}
    result, error = runner.check("def f():\n    return 1\n", task, tmp_path)
    assert result == "red"
    assert ("sandbox-exec" in error) or ("bwrap" in error)
    assert not (tmp_path / "mod.py").exists()


def test_check_test_module_collects_without_sandbox_tool(monkeypatch):
    """test_check.py must skip its sandbox tests, not crash during collection."""
    source = (runner.ROOT / "tests" / "test_check.py").read_text()
    assert "sandbox_available" in source
