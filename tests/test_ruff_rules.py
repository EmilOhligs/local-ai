"""The machine check lints for errors, not for style (draft, deviation 1).

ruff 0.17 added import sorting (I001) to the rules that `ruff check --isolated`
applies by default. In the pilot runs 24 of the 27 red task/seed
combinations ended on I001 alone. The check therefore names
its rules explicitly: ruff's former defaults E4, E7, E9 and F (syntax errors,
undefined names, unused imports and variables), independent of the ruff version.
"""

import subprocess
import sys

import pytest

import runner

TASK = {
    "target_file": "mod.py",
    "tests_file": "test_mod.py",
    "tests": "from mod import f\n\n\ndef test_f():\n    assert f() == 1\n",
}
# Unsorted imports and one blank line before def: style only, must not be red.
STYLE_ONLY = (
    "from decimal import Decimal, ROUND_HALF_EVEN\n\n"
    "def f():\n    return int(Decimal(1).quantize(Decimal(1), rounding=ROUND_HALF_EVEN))\n"
)


def test_rules_are_the_former_ruff_defaults():
    assert runner.RUFF_RULES == "E4,E7,E9,F"


def test_ruff_step_selects_the_rules_explicitly(monkeypatch, tmp_path):
    commands = []

    def fake_run(cmd, **kwargs):
        commands.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(runner, "sandbox_available", lambda: True)
    monkeypatch.setattr(runner, "sandbox_prefix", lambda workspace: [])
    monkeypatch.setattr(runner.subprocess, "run", fake_run)
    assert runner.check("def f():\n    return 1\n", TASK, tmp_path) == ("green", "")
    ruff = next(c for c in commands if "ruff" in c)
    assert "--isolated" in ruff
    assert ruff[ruff.index("--select") + 1] == runner.RUFF_RULES


def ruff(path):
    return subprocess.run(
        [sys.executable, "-m", "ruff", "check", "--isolated", "--no-cache",
         "--select", runner.RUFF_RULES, str(path)],
        capture_output=True, text=True, check=False,
    )  # fmt: skip


def test_style_only_code_passes_the_rules(tmp_path):
    path = tmp_path / "mod.py"
    path.write_text(STYLE_ONLY)
    assert ruff(path).returncode == 0


@pytest.mark.parametrize(
    "code, rule",
    [
        ("import os\n\n\ndef f():\n    return 1\n", "F401"),
        ("def f():\n    return undefined_name\n", "F821"),
        ("def f():\n    x = 1\n    return 1\n", "F841"),
    ],
)
def test_real_errors_stay_red(tmp_path, code, rule):
    path = tmp_path / "mod.py"
    path.write_text(code)
    result = ruff(path)
    assert result.returncode != 0
    assert rule in result.stdout


def test_reference_solutions_pass_the_rules():
    for path in sorted((runner.ROOT / "experiment" / "reference").glob("*.py")):
        assert ruff(path).returncode == 0, path.name
