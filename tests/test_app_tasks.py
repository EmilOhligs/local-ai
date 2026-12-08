import json

import ollama
import pytest
from streamlit.testing.v1 import AppTest

import runner

ROOT = runner.ROOT


def task(task_id, goal):
    return {
        "id": task_id,
        "goal": goal,
        "target_file": "mod.py",
        "signature": "def f() -> int:",
        "requirements": ["Returns 1."],
        "context": "",
        "tests_file": "test_mod.py",
        "tests": "",
    }


@pytest.fixture
def base(tmp_path, monkeypatch):
    for folder in ["tasks", "reviews", "verdicts", "runs"]:
        (tmp_path / folder).mkdir()
    for task_id, goal in [("T01", "One"), ("T02", "Two"), ("T03", "Three")]:
        (tmp_path / "tasks" / f"{task_id}.json").write_text(
            json.dumps(task(task_id, goal))
        )
    (tmp_path / "reviews" / "T02.json").write_text(
        json.dumps({"task_id": "T02", "code": "def f() -> int:\n    return 2\n"})
    )
    (tmp_path / "runs" / "T02.log").write_text("Attempt 1: green in 1.2 s\n")
    (tmp_path / "runs" / "T03.lock").touch()
    monkeypatch.setattr(runner, "ROOT", tmp_path)

    def broken_list():
        raise ConnectionError("Ollama is not running")

    monkeypatch.setattr(ollama, "list", broken_list)
    return tmp_path


@pytest.fixture
def started(monkeypatch):
    calls = []

    def fake_run_task(task_id, base):
        calls.append((task_id, base))

    monkeypatch.setattr(runner, "run_task", fake_run_task)
    return calls


def tasks_page():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    return at.switch_page("pages/tasks.py").run()


def test_table_shows_all_tasks_with_status(base, started):
    at = tasks_page()
    table = at.dataframe[0].value
    assert list(table["Task"]) == ["T01", "T02", "T03"]
    assert list(table["Goal"]) == ["One", "Two", "Three"]
    assert list(table["Status"]) == ["open", "in review", "running"]
    assert not at.exception


def test_log_and_code_per_task(base, started):
    at = tasks_page()
    codes = [c.value for c in at.code]  # st.code drops the last line break
    assert "Attempt 1: green in 1.2 s" in codes
    assert "def f() -> int:\n    return 2" in codes


def test_start_button_runs_task(base, started):
    at = tasks_page()
    at.button(key="start_T01").click().run()
    assert started == [("T01", base)]
    assert not at.exception


def test_running_task_cannot_be_started(base, started):
    at = tasks_page()
    assert at.button(key="start_T03").disabled
    assert not at.button(key="start_T01").disabled


def test_start_all_open_tasks(base, started):
    (base / "tasks" / "T04.json").write_text(json.dumps(task("T04", "Four")))
    at = tasks_page()
    at.button(key="start_all").click().run()
    assert started == [("T01", base), ("T04", base)]


def test_error_while_running_is_shown(base, monkeypatch):
    def failing_run_task(task_id, base):
        raise ConnectionError("Ollama is not running")

    monkeypatch.setattr(runner, "run_task", failing_run_task)
    at = tasks_page()
    at.button(key="start_T01").click().run()
    assert any("Ollama is not running" in e.value for e in at.error)
    assert not at.exception
