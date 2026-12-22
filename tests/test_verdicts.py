import json

import pytest

import runner

TASK = {
    "id": "T01",
    "goal": "Return one.",
    "target_file": "mod.py",
    "signature": "def f() -> int:",
    "requirements": ["Returns 1."],
    "context": "Example.",
    "tests_file": "test_mod.py",
    "tests": "from mod import f\n\n\ndef test_f():\n    assert f() == 1\n",
}
CODE = "def f() -> int:\n    return 1\n"
NEW_TEST = "def test_type():\n    assert isinstance(f(), int)\n"


@pytest.fixture
def base(tmp_path):
    for folder in ["tasks", "reviews", "verdicts", "runs"]:
        (tmp_path / folder).mkdir()
    write(tmp_path, "tasks", TASK)
    return tmp_path


def write(base, folder, data, task_id="T01"):
    (base / folder / f"{task_id}.json").write_text(json.dumps(data))


def write_review(base, revision=0):
    write(base, "reviews", {"task_id": "T01", "code": CODE, "revision": revision})


def write_verdict(base, verdict, new_tests="", feedback="FAILED: type missing"):
    write(
        base,
        "verdicts",
        {
            "task_id": "T01",
            "verdict": verdict,
            "issues": ["type missing"],
            "feedback_for_coder": feedback,
            "new_tests": new_tests,
        },
    )


@pytest.fixture
def runs(monkeypatch):
    calls = []
    monkeypatch.setattr(
        runner, "run_task", lambda task_id, **kwargs: calls.append((task_id, kwargs))
    )
    return calls


def task_tests(base):
    return json.loads((base / "tasks" / "T01.json").read_text())["tests"]


# Status


def test_status_open(base):
    assert runner.status("T01", base=base) == "open"


def test_status_running_wins(base):
    write_review(base)
    write_verdict(base, "ACCEPT")
    (base / "runs" / "T01.lock").touch()
    assert runner.status("T01", base=base) == "running"


def test_status_in_review(base):
    write_review(base)
    assert runner.status("T01", base=base) == "in review"


@pytest.mark.parametrize(
    "verdict, expected",
    [("ACCEPT", "accepted"), ("REVISE", "revise"), ("REPLAN", "replan")],
)
def test_status_from_verdict(base, verdict, expected):
    write_review(base)
    write_verdict(base, verdict)
    assert runner.status("T01", base=base) == expected


def test_status_ignores_old_verdicts(base):
    write_review(base, revision=1)
    write(base, "verdicts", {"task_id": "T01", "verdict": "REVISE"}, task_id="T01.r0")
    assert runner.status("T01", base=base) == "in review"


# Verdicts


@pytest.mark.parametrize("verdict", ["ACCEPT", "REPLAN"])
def test_accept_and_replan_start_nothing(base, runs, verdict):
    write_review(base)
    write_verdict(base, verdict, new_tests=NEW_TEST)

    assert runner.apply_verdict("T01", base=base) is None

    assert runs == []
    assert task_tests(base) == TASK["tests"]
    assert (base / "verdicts" / "T01.json").exists()


def test_revise_appends_tests_and_restarts_with_feedback(base, runs):
    write_review(base)
    write_verdict(base, "REVISE", new_tests=NEW_TEST)
    model = object()

    runner.apply_verdict("T01", model=model, base=base)

    assert task_tests(base) == TASK["tests"] + "\n\n" + NEW_TEST
    [(task_id, kwargs)] = runs
    assert task_id == "T01"
    assert kwargs["model"] is model
    assert kwargs["base"] == base
    assert kwargs["revision"] == 1
    assert CODE in kwargs["feedback"]
    assert "FAILED: type missing" in kwargs["feedback"]
    assert not (base / "verdicts" / "T01.json").exists()
    assert (base / "verdicts" / "T01.r0.json").exists()
    assert runner.status("T01", base=base) == "in review"


def test_revise_without_new_tests_keeps_tests(base, runs):
    write_review(base)
    write_verdict(base, "REVISE")

    runner.apply_verdict("T01", base=base)

    assert task_tests(base) == TASK["tests"]
    assert len(runs) == 1


def test_second_revise_round(base, runs):
    write_review(base, revision=1)
    write_verdict(base, "REVISE")

    runner.apply_verdict("T01", base=base)

    assert runs[0][1]["revision"] == 2
    assert (base / "verdicts" / "T01.r1.json").exists()


def test_no_third_revise_round(base, runs):
    write_review(base, revision=2)
    write_verdict(base, "REVISE", new_tests=NEW_TEST)

    with pytest.raises(ValueError):
        runner.apply_verdict("T01", base=base)

    assert runs == []
    assert task_tests(base) == TASK["tests"]
    assert (base / "verdicts" / "T01.json").exists()


@pytest.mark.parametrize(
    "verdict",
    [
        {"task_id": "T01", "verdict": "MAYBE"},
        {"task_id": "T02", "verdict": "ACCEPT"},
    ],
)
def test_invalid_verdict(base, runs, verdict):
    write_review(base)
    write(base, "verdicts", verdict)

    with pytest.raises(ValueError):
        runner.apply_verdict("T01", base=base)
    assert runs == []


def test_revise_needs_failed_feedback(base, runs):
    write_review(base)
    write_verdict(base, "REVISE", feedback="Please check the type")

    with pytest.raises(ValueError):
        runner.apply_verdict("T01", base=base)
    assert runs == []


# run_task with feedback


def test_run_task_with_feedback_and_revision(base, monkeypatch):
    monkeypatch.setattr(runner, "check", lambda code, task, workspace: ("green", ""))
    seen = []
    answer = f"CHECKLIST:\n- ok\n<<<FILE mod.py>>>\n{CODE}<<<END>>>\n"

    def model(messages):
        seen.append(messages[-1]["content"])
        return answer

    review = runner.run_task(
        "T01", model=model, base=base, feedback="FAILED: type missing", revision=1
    )

    assert review["revision"] == 1
    assert "FAILED: type missing" in seen[0]
    assert TASK["goal"] in seen[0]


def test_new_run_puts_task_back_in_review(base, monkeypatch):
    monkeypatch.setattr(runner, "check", lambda code, task, workspace: ("red", "x"))
    write_review(base)
    write_verdict(base, "ACCEPT")
    old = (base / "verdicts" / "T01.json").read_text()

    runner.run_task("T01", model=lambda messages: "", base=base)

    assert runner.status("T01", base=base) == "in review"
    assert (base / "verdicts" / "T01.old1.json").read_text() == old


# CLI


def test_cli_status_lists_all_tasks(base, capsys):
    write(base, "tasks", {**TASK, "id": "T02"}, task_id="T02")
    write_review(base)

    runner.main(["status"], base=base)

    assert capsys.readouterr().out.splitlines() == ["T01: in review", "T02: open"]
