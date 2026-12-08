import json

import ollama
import pytest
from streamlit.testing.v1 import AppTest

import runner

ROOT = runner.ROOT
REVIEW_MD = (ROOT / "prompts" / "review.md").read_text()


def write(base, folder, task_id, data):
    (base / folder / f"{task_id}.json").write_text(json.dumps(data))


def review(task_id, result="green", error=""):
    return {
        "task_id": task_id,
        "task": {"id": task_id, "goal": f"Goal {task_id}"},
        "attempts": 1,
        "machine_result": result,
        "last_error": error,
        "checklist": "- ok",
        "code": f"def f():\n    return '{task_id}'\n",
        "revision": 0,
    }


def verdict(task_id, kind):
    return {
        "task_id": task_id,
        "verdict": kind,
        "issues": [f"Flaw {task_id}"],
        "feedback_for_coder": "FAILED: flaw",
        "new_tests": "",
    }


@pytest.fixture
def base(tmp_path, monkeypatch):
    for folder in ["tasks", "reviews", "verdicts", "runs"]:
        (tmp_path / folder).mkdir()
    for task_id in ["T01", "T02", "T03", "T04", "T05"]:
        write(tmp_path, "tasks", task_id, {"id": task_id, "goal": f"Goal {task_id}"})
    write(tmp_path, "reviews", "T01", review("T01"))
    write(tmp_path, "reviews", "T05", review("T05", "red", "assert 2 == 1"))
    for task_id, kind in [("T02", "ACCEPT"), ("T03", "REVISE")]:
        write(tmp_path, "reviews", task_id, review(task_id))
        write(tmp_path, "verdicts", task_id, verdict(task_id, kind))
    monkeypatch.setattr(runner, "ROOT", tmp_path)

    def broken_list():
        raise ConnectionError("Ollama is not running")

    monkeypatch.setattr(ollama, "list", broken_list)
    return tmp_path


def review_page():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    return at.switch_page("pages/review.py").run()


def texts(at):
    return "\n".join(e.value for e in [*at.markdown, *at.code, *at.caption])


def saved_verdict(base, task_id):
    return json.loads((base / "verdicts" / f"{task_id}.json").read_text())


def test_open_reviews_are_listed(base):
    at = review_page()
    labels = [e.label for e in at.expander]
    assert any("T01" in label for label in labels)
    assert any("T05" in label for label in labels)
    assert not any("T04" in label for label in labels)
    assert "assert 2 == 1" in texts(at)
    assert not at.exception


def test_review_prompt_contains_instructions_and_review(base):
    at = review_page()
    prompts = [c.value for c in at.code if c.value.startswith(REVIEW_MD.strip()[:40])]
    t01 = [p for p in prompts if '"task_id": "T01"' in p]
    assert len(t01) == 1
    assert REVIEW_MD.strip() in t01[0]
    assert "return 'T01'" in t01[0]


def test_manual_accept_writes_verdict(base):
    at = review_page()
    at.button(key="accept_T01").click().run()
    saved = saved_verdict(base, "T01")
    assert saved["task_id"] == "T01"
    assert saved["verdict"] == "ACCEPT"
    assert runner.status("T01", base=base) == "accepted"
    assert not at.exception


def test_manual_reject_writes_replan(base):
    at = review_page()
    at.button(key="reject_T01").click().run()
    assert saved_verdict(base, "T01")["verdict"] == "REPLAN"
    assert runner.status("T01", base=base) == "replan"


def test_verdicts_are_shown(base):
    at = review_page()
    shown = texts(at)
    assert "ACCEPT" in shown and "Flaw T02" in shown
    assert "REVISE" in shown and "Flaw T03" in shown


def test_only_revise_can_be_applied(base, monkeypatch):
    applied = []
    monkeypatch.setattr(
        runner, "apply_verdict", lambda task_id, base: applied.append((task_id, base))
    )
    at = review_page()
    keys = [b.key for b in at.button]
    assert "revise_T02" not in keys
    at.button(key="revise_T03").click().run()
    assert applied == [("T03", base)]


def test_error_while_applying_is_shown(base, monkeypatch):
    def failing_apply(task_id, base):
        raise ValueError("At most 2 REVISE rounds")

    monkeypatch.setattr(runner, "apply_verdict", failing_apply)
    at = review_page()
    at.button(key="revise_T03").click().run()
    assert any("At most 2 REVISE rounds" in e.value for e in at.error)
    assert not at.exception
