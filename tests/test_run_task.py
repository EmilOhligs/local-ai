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
ANSWER = "CHECKLIST:\n- Returns 1: return 1\n<<<FILE mod.py>>>\ndef f() -> int:\n    return 1\n<<<END>>>\n"


@pytest.fixture
def base(tmp_path):
    (tmp_path / "tasks").mkdir()
    (tmp_path / "tasks" / "T01.json").write_text(json.dumps(TASK))
    return tmp_path


class FakeModel:
    def __init__(self, answers):
        self.answers = list(answers)
        self.calls = []

    def __call__(self, messages):
        self.calls.append([dict(m) for m in messages])
        return self.answers.pop(0)


@pytest.fixture
def checks(monkeypatch):
    """Replaces runner.check; results is the list of results, one per call."""
    calls = []
    results = []

    def fake_check(code, task, workspace):
        calls.append((code, task, workspace))
        return results.pop(0)

    monkeypatch.setattr(runner, "check", fake_check)
    return calls, results


def review(base):
    return json.loads((base / "reviews" / "T01.json").read_text())


def test_green_on_first_attempt(base, checks):
    calls, results = checks
    results.append(("green", ""))
    model = FakeModel([ANSWER])

    result = runner.run_task("T01", model=model, base=base)

    assert result == review(base)
    assert result == {
        "task_id": "T01",
        "task": TASK,
        "attempts": 1,
        "machine_result": "green",
        "last_error": "",
        "checklist": "- Returns 1: return 1",
        "code": "def f() -> int:\n    return 1\n",
        "revision": 0,
    }
    assert calls == [("def f() -> int:\n    return 1\n", TASK, base / "workspace")]
    system, user = model.calls[0]
    assert system == {
        "role": "system",
        "content": (runner.ROOT / "prompts" / "coder.txt").read_text(),
    }
    assert user["role"] == "user"
    for part in [
        TASK["goal"],
        TASK["target_file"],
        TASK["signature"],
        "Returns 1.",
        TASK["context"],
        TASK["tests"],
        "<<<FILE mod.py>>>",  # real header line, otherwise the model copies the placeholder
    ]:
        assert part in user["content"]
    assert not (base / "runs" / "T01.lock").exists()


def test_green_on_third_attempt_feeds_back_errors(base, checks):
    _, results = checks
    results.extend([("red", "error one"), ("red", "error two"), ("green", "")])
    model = FakeModel([ANSWER] * 3)

    result = runner.run_task("T01", model=model, base=base)

    assert result["attempts"] == 3
    assert result["machine_result"] == "green"
    assert result["last_error"] == ""
    second, third = model.calls[1], model.calls[2]
    assert second[-2] == {"role": "assistant", "content": ANSWER}
    assert second[-1] == {"role": "user", "content": "FAILED: error one"}
    assert third[-1] == {"role": "user", "content": "FAILED: error two"}


def test_three_times_red(base, checks):
    _, results = checks
    results.extend([("red", "a"), ("red", "b"), ("red", "c")])
    model = FakeModel([ANSWER] * 3)

    result = runner.run_task("T01", model=model, base=base)

    assert len(model.calls) == 3
    assert result["attempts"] == 3
    assert result["machine_result"] == "red"
    assert result["last_error"] == "c"
    assert review(base) == result


def test_parse_error_counts_as_attempt(base, checks):
    calls, results = checks
    results.append(("green", ""))
    model = FakeModel(["Here is the code: return 1", ANSWER])

    result = runner.run_task("T01", model=model, base=base)

    assert result["attempts"] == 2
    assert result["machine_result"] == "green"
    assert len(calls) == 1
    assert model.calls[1][-1]["content"].startswith("FAILED: ")


def test_parse_error_on_last_attempt(base, checks):
    model = FakeModel(["broken"] * 3)

    result = runner.run_task("T01", model=model, base=base)

    assert result["machine_result"] == "red"
    assert result["code"] == ""
    assert result["last_error"]


def test_log_has_one_line_per_attempt_with_duration(base, checks):
    _, results = checks
    results.extend([("red", "error one\nsecond line"), ("green", "")])

    runner.run_task("T01", model=FakeModel([ANSWER] * 2), base=base)

    lines = (base / "runs" / "T01.log").read_text().splitlines()
    assert len(lines) == 2
    assert "Attempt 1" in lines[0] and "red" in lines[0] and " s" in lines[0]
    assert "error one" in lines[0]
    assert "Attempt 2" in lines[1] and "green" in lines[1]


def test_lock_exists_during_run_and_is_removed_on_error(base, checks):
    lock = base / "runs" / "T01.lock"

    def broken_model(messages):
        assert lock.exists()
        raise ConnectionError("Ollama is not running")

    with pytest.raises(ConnectionError):
        runner.run_task("T01", model=broken_model, base=base)
    assert not lock.exists()


def test_running_task_is_not_started_twice(base, checks):
    (base / "runs").mkdir()
    (base / "runs" / "T01.lock").touch()
    model = FakeModel([ANSWER])

    with pytest.raises(RuntimeError):
        runner.run_task("T01", model=model, base=base)
    assert model.calls == []
    assert (base / "runs" / "T01.lock").exists()


def test_ask_model_uses_local_coder(monkeypatch):
    seen = {}

    def fake_chat(**kwargs):
        seen.update(kwargs)
        return {"message": {"content": "Answer"}}

    monkeypatch.setattr(runner.ollama, "chat", fake_chat)
    messages = [{"role": "user", "content": "hi"}]

    assert runner.ask_model(messages) == "Answer"
    assert seen["model"] == "qwen2.5-coder:7b"
    assert seen["messages"] == messages
    assert seen["options"] == {"temperature": 0.15, "num_ctx": 8192}


def test_cli_run_one_task(base, monkeypatch):
    started = []
    monkeypatch.setattr(
        runner, "run_task", lambda task_id, base: started.append(task_id)
    )

    runner.main(["run", "T01"], base=base)

    assert started == ["T01"]


def test_cli_run_all_starts_tasks_without_review(base, monkeypatch):
    for task_id in ["T02", "T03"]:
        (base / "tasks" / f"{task_id}.json").write_text(
            json.dumps({**TASK, "id": task_id})
        )
    (base / "reviews").mkdir()
    (base / "reviews" / "T02.json").write_text("{}")
    started = []
    monkeypatch.setattr(
        runner, "run_task", lambda task_id, base: started.append(task_id)
    )

    runner.main(["run", "--all"], base=base)

    assert started == ["T01", "T03"]
