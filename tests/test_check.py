from pathlib import Path

import pytest

from runner import ROOT, check, sandbox_available

TASK = {
    "target_file": "mod.py",
    "tests_file": "test_mod.py",
    "tests": "from mod import f\n\n\ndef test_f():\n    assert f() == 1\n",
}
GOOD = "def f():\n    return 1\n"
# Inside an outer sandbox (e.g. Claude Code) or without the tool, the sandbox cannot start.
SANDBOX = sandbox_available()
needs_sandbox = pytest.mark.skipif(
    not SANDBOX, reason="sandbox-exec (macOS) or bwrap (Linux) cannot start here"
)
# Messages of a blocked escape: sandbox-exec (macOS) denies with EPERM/EACCES;
# bwrap (Linux) has no network, a read-only project and a hidden home folder.
BLOCKED = (
    "PermissionError",
    "not permitted",
    "Network is unreachable",
    "Read-only file system",
    "No such file or directory",
)


def run(code, tmp_path, timeout=5):
    return check(code, TASK, tmp_path, timeout=timeout)


@needs_sandbox
def test_good_code_is_green(tmp_path):
    assert run(GOOD, tmp_path) == ("green", "")
    assert (tmp_path / "mod.py").read_text() == GOOD
    assert (tmp_path / "test_mod.py").read_text() == TASK["tests"]


@needs_sandbox
def test_failing_test_is_red(tmp_path):
    result, error = run("def f():\n    return 2\n", tmp_path)
    assert result == "red"
    assert "assert 2 == 1" in error


@needs_sandbox
def test_ruff_error_is_red(tmp_path):
    result, error = run("import os\n\n\n" + GOOD, tmp_path)
    assert result == "red"
    assert "F401" in error


@needs_sandbox
def test_endless_loop_is_red(tmp_path):
    result, error = run(
        "def f():\n    while True:\n        pass\n", tmp_path, timeout=2
    )
    assert result == "red"
    assert "Time limit" in error


@needs_sandbox
def test_error_is_shortened(tmp_path):
    code = GOOD + "".join(
        f"\n\ndef g{i}():\n    return undefined_{i}\n" for i in range(200)
    )
    result, error = run(code, tmp_path)
    assert result == "red"
    assert 0 < len(error) <= 2000


@needs_sandbox
@pytest.mark.parametrize(
    "escape",
    [
        "import socket\n\nsocket.create_connection(('1.1.1.1', 53), timeout=2)\n",
        "import os\n\nos.listdir(os.path.expanduser('~'))\n",
        "import os\n\nos.listdir(os.path.expanduser('~/.ssh'))\n",
        f"with open({str(ROOT / 'escape.txt')!r}, 'w') as fh:\n    fh.write('x')\n",
    ],
    ids=["network", "read-home", "read-ssh", "write-outside"],
)
def test_sandbox_blocks_escape(tmp_path, escape):
    escaped = ROOT / "escape.txt"
    try:
        result, error = run(escape + "\n\n" + GOOD, tmp_path)
        assert result == "red"
        assert any(message in error for message in BLOCKED)
        assert not escaped.exists()
    finally:
        escaped.unlink(missing_ok=True)


def test_root_is_project_folder():
    assert ROOT == Path(__file__).parent.parent


@pytest.mark.skipif(SANDBOX, reason="only without a sandbox")
def test_without_sandbox_is_red_and_runs_nothing(tmp_path):
    result, error = run(GOOD, tmp_path)
    assert result == "red"
    assert "sandbox-exec" in error
