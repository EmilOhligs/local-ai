"""What the machine check lints, and that the tools are pinned.

ruff checks only the model's file: the tests are written by Claude, and a
lint finding in them says nothing about the model. The sandbox is replaced by
an empty prefix, so these tests run without sandbox-exec or bwrap.
"""

import pytest

import runner

GOOD = "def f():\n    return 1\n"
TESTS = "from mod import f\n\n\ndef test_f():\n    assert f() == 1\n"


@pytest.fixture
def no_sandbox(monkeypatch):
    monkeypatch.setattr(runner, "sandbox_available", lambda: True)
    monkeypatch.setattr(runner, "sandbox_prefix", lambda workspace: [])


def task(tests=TESTS):
    return {"target_file": "mod.py", "tests_file": "test_mod.py", "tests": tests}


def test_lint_finding_in_tests_does_not_make_check_red(no_sandbox, tmp_path):
    tests = "import os\n\n" + TESTS
    assert runner.check(GOOD, task(tests), tmp_path) == ("green", "")


def test_lint_finding_in_model_code_still_makes_check_red(no_sandbox, tmp_path):
    result, error = runner.check("import os\n\n\n" + GOOD, task(), tmp_path)
    assert result == "red"
    assert "F401" in error


def test_other_files_in_workspace_are_not_linted(no_sandbox, tmp_path):
    (tmp_path / "test_hidden_e01.py").write_text("import os\n")
    assert runner.check(GOOD, task(), tmp_path) == ("green", "")


def test_requirements_are_pinned():
    lines = (runner.ROOT / "requirements.txt").read_text().split()
    assert lines, "requirements.txt is empty"
    for line in lines:
        assert "==" in line, f"{line} is not pinned to one version"
