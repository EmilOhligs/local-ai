"""Specification tests for experiment.py (draft, written before the code).

experiment.py runs the fixed task set experiment/tasks/E*.json under several
seeds, scores each run against the hidden tests in experiment/hidden/, and
aggregates everything into experiment/results.json.

No test calls the real Ollama model; the model and runner.check are replaced.
"""

import json
import statistics

import pytest

import experiment
import runner

TASK = {
    "id": "E01",
    "goal": "Return one.",
    "target_file": "mod.py",
    "signature": "def f() -> int:",
    "requirements": ["Returns 1."],
    "context": "Example.",
    "tests_file": "test_mod.py",
    "tests": "from mod import f\n\n\ndef test_f():\n    assert f() == 1\n",
}
HIDDEN = "from mod import f\n\n\ndef test_hidden():\n    assert f() == 1\n    assert isinstance(f(), int)\n"


def answer(body="    return 1\n"):
    return f"CHECKLIST:\n- Returns 1: done\n<<<FILE mod.py>>>\ndef f() -> int:\n{body}<<<END>>>\n"


GOOD = answer()
BAD = answer("    return 2\n")
BROKEN = "no file block at all"


@pytest.fixture
def exp(tmp_path):
    """Experiment folder with one task, its hidden tests and an empty work folder."""
    root = tmp_path / "experiment"
    (root / "tasks").mkdir(parents=True)
    (root / "hidden").mkdir()
    (root / "tasks" / "E01.json").write_text(json.dumps(TASK))
    (root / "hidden" / "E01.py").write_text(HIDDEN)
    return root


class FakeModel:
    def __init__(self, answers):
        self.answers = list(answers)
        self.calls = 0

    def __call__(self, messages):
        self.calls += 1
        return self.answers.pop(0)


@pytest.fixture
def checks(monkeypatch):
    """runner.check is replaced: code containing 'return 1' is green for every test file."""
    seen = []

    def fake_check(code, task, workspace, timeout=runner.TIMEOUT):
        seen.append((task["tests_file"], task["tests"]))
        return ("green", "") if "return 1" in code else ("red", "assert 2 == 1")

    monkeypatch.setattr(runner, "check", fake_check)
    return seen


def records(exp):
    lines = (exp / "work" / "runs.jsonl").read_text().splitlines()
    return [json.loads(line) for line in lines]


# --- seeded model ---------------------------------------------------------


def test_seeded_model_passes_seed_and_fixed_settings():
    calls = []

    def fake_chat(model, messages, options):
        calls.append((model, options))
        return {"message": {"content": "ok"}}

    ask = experiment.seeded_model(3, chat=fake_chat)
    assert ask([{"role": "user", "content": "hi"}]) == "ok"
    model, options = calls[0]
    assert model == runner.MODEL
    assert options == {**runner.OPTIONS, "seed": 3}


# --- stage 1: machine runs ------------------------------------------------


def test_machine_run_green_first_attempt(exp, checks):
    experiment.run_machine(seed=1, exp_dir=exp, model=FakeModel([GOOD]))
    (rec,) = records(exp)
    assert rec["task_id"] == "E01"
    assert rec["seed"] == 1
    assert rec["stage"] == "machine"
    assert rec["revision"] == 0
    assert rec["attempts"] == 1
    assert rec["machine_result"] == "green"
    assert rec["first_attempt_visible"] == "green"
    assert rec["first_attempt_hidden"] == "green"
    assert rec["final_hidden"] == "green"
    assert len(rec["seconds"]) == 1
    assert rec["model"] == runner.MODEL


def test_machine_run_green_on_third_attempt(exp, checks):
    experiment.run_machine(seed=2, exp_dir=exp, model=FakeModel([BAD, BROKEN, GOOD]))
    (rec,) = records(exp)
    assert rec["attempts"] == 3
    assert rec["first_attempt_visible"] == "red"
    assert rec["first_attempt_hidden"] == "red"
    assert rec["final_hidden"] == "green"
    assert len(rec["seconds"]) == 3


def test_unparseable_first_answer_counts_as_red(exp, checks):
    experiment.run_machine(seed=1, exp_dir=exp, model=FakeModel([BROKEN, GOOD]))
    (rec,) = records(exp)
    assert rec["first_attempt_visible"] == "red"
    assert rec["first_attempt_hidden"] == "red"


def test_hidden_tests_are_used_for_hidden_score(exp, checks):
    experiment.run_machine(seed=1, exp_dir=exp, model=FakeModel([GOOD]))
    assert (TASK["tests_file"], TASK["tests"]) in checks
    hidden = [t for f, t in checks if t == HIDDEN]
    assert hidden, "the hidden tests were never run"
    assert all(f != TASK["tests_file"] for f, t in checks if t == HIDDEN)


def test_hidden_tests_never_reach_the_model(exp, checks):
    seen = []

    def model(messages):
        seen.append(json.dumps(messages))
        return GOOD

    experiment.run_machine(seed=1, exp_dir=exp, model=model)
    assert all("test_hidden" not in m and "isinstance(f(), int)" not in m for m in seen)


def test_each_seed_has_its_own_folder(exp, checks):
    experiment.run_machine(seed=1, exp_dir=exp, model=FakeModel([GOOD]))
    experiment.run_machine(seed=2, exp_dir=exp, model=FakeModel([GOOD]))
    assert (exp / "work" / "s1" / "reviews" / "E01.json").exists()
    assert (exp / "work" / "s2" / "reviews" / "E01.json").exists()
    assert [r["seed"] for r in records(exp)] == [1, 2]


def test_task_files_are_not_changed(exp, checks):
    before = (exp / "tasks" / "E01.json").read_text()
    experiment.run_machine(seed=1, exp_dir=exp, model=FakeModel([GOOD]))
    assert (exp / "tasks" / "E01.json").read_text() == before


def test_existing_run_is_not_repeated(exp, checks):
    experiment.run_machine(seed=1, exp_dir=exp, model=FakeModel([GOOD]))
    model = FakeModel([])
    experiment.run_machine(seed=1, exp_dir=exp, model=model)
    assert model.calls == 0
    assert len(records(exp)) == 1


def test_task_filter(exp, checks):
    other = {**TASK, "id": "E02"}
    (exp / "tasks" / "E02.json").write_text(json.dumps(other))
    (exp / "hidden" / "E02.py").write_text(HIDDEN)
    experiment.run_machine(seed=1, exp_dir=exp, model=FakeModel([GOOD]), task_ids=["E02"])
    assert [r["task_id"] for r in records(exp)] == ["E02"]


def test_missing_hidden_tests_stop_before_any_model_call(exp, checks):
    (exp / "hidden" / "E01.py").unlink()
    model = FakeModel([GOOD])
    with pytest.raises(FileNotFoundError):
        experiment.run_machine(seed=1, exp_dir=exp, model=model)
    assert model.calls == 0


# --- stage 2: reviewer verdicts -------------------------------------------


def write_verdict(exp, seed, verdict, feedback="FAILED: return 1", new_tests=""):
    folder = exp / "work" / f"s{seed}" / "verdicts"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "E01.json").write_text(
        json.dumps(
            {
                "task_id": "E01",
                "verdict": verdict,
                "issues": [],
                "feedback_for_coder": feedback,
                "new_tests": new_tests,
            }
        )
    )


def test_revise_runs_again_and_records_revision(exp, checks):
    experiment.run_machine(seed=1, exp_dir=exp, model=FakeModel([BAD, BAD, BAD]))
    write_verdict(exp, 1, "REVISE")
    experiment.run_revisions(seed=1, exp_dir=exp, model=FakeModel([GOOD]))
    rec = records(exp)[-1]
    assert rec["stage"] == "revision"
    assert rec["revision"] == 1
    assert rec["verdict"] == "REVISE"
    assert rec["final_hidden"] == "green"


def test_accept_and_replan_are_recorded_without_model_call(exp, checks):
    experiment.run_machine(seed=1, exp_dir=exp, model=FakeModel([GOOD]))
    write_verdict(exp, 1, "ACCEPT", feedback="FAILED: none")
    model = FakeModel([])
    experiment.run_revisions(seed=1, exp_dir=exp, model=model)
    rec = records(exp)[-1]
    assert model.calls == 0
    assert rec["stage"] == "verdict"
    assert rec["verdict"] == "ACCEPT"
    assert rec["final_hidden"] == "green"


def test_revision_without_verdicts_does_nothing(exp, checks):
    experiment.run_machine(seed=1, exp_dir=exp, model=FakeModel([GOOD]))
    experiment.run_revisions(seed=1, exp_dir=exp, model=FakeModel([]))
    assert len(records(exp)) == 1


# --- results.json ---------------------------------------------------------


def fake_records(exp, rows):
    (exp / "work").mkdir(exist_ok=True)
    with (exp / "work" / "runs.jsonl").open("w") as fh:
        for row in rows:
            base = {
                "stage": "machine",
                "revision": 0,
                "attempts": 1,
                "machine_result": "green",
                "first_attempt_visible": "green",
                "first_attempt_hidden": "green",
                "final_hidden": "green",
                "seconds": [10.0],
                "model": runner.MODEL,
            }
            fh.write(json.dumps({**base, **row}) + "\n")


def test_results_mean_and_std_over_seeds(exp):
    rows = []
    # seed 1: 2 of 2 tasks hidden-green after stage (b); seed 2: 1 of 2.
    for seed, finals in [(1, ["green", "green"]), (2, ["green", "red"])]:
        for task, final in zip(["E01", "E02"], finals):
            rows.append({"task_id": task, "seed": seed, "final_hidden": final,
                         "first_attempt_hidden": "red"})
    fake_records(exp, rows)
    res = experiment.aggregate(exp)
    b = res["conditions"]["b_machine_feedback"]
    assert b["per_seed"] == {"1": 1.0, "2": 0.5}
    assert b["mean"] == pytest.approx(0.75)
    assert b["std"] == pytest.approx(statistics.stdev([1.0, 0.5]))
    assert b["seeds"] == [1, 2]
    assert res["conditions"]["a_single_attempt"]["mean"] == 0.0
    assert res["n_tasks"] == 2


def test_results_condition_c_uses_last_record_per_task(exp):
    fake_records(exp, [
        {"task_id": "E01", "seed": 1, "final_hidden": "red"},
        {"task_id": "E01", "seed": 1, "stage": "revision", "revision": 1,
         "verdict": "REVISE", "final_hidden": "green"},
    ])
    res = experiment.aggregate(exp)
    c = res["conditions"]["c_with_reviewer"]
    assert c["per_seed"] == {"1": 1.0}
    assert c["complete"] is True


def test_results_condition_c_marked_incomplete_without_verdicts(exp):
    fake_records(exp, [{"task_id": "E01", "seed": 1}])
    res = experiment.aggregate(exp)
    assert res["conditions"]["c_with_reviewer"]["complete"] is False


def test_results_file_has_provenance(exp):
    fake_records(exp, [{"task_id": "E01", "seed": 1}])
    experiment.main(["results"], exp_dir=exp)
    res = json.loads((exp / "results.json").read_text())
    for key in ("model", "options", "seeds", "n_tasks", "generated_at", "conditions", "per_task"):
        assert key in res
    assert res["options"]["temperature"] == runner.OPTIONS["temperature"]


def test_single_seed_has_no_std(exp):
    fake_records(exp, [{"task_id": "E01", "seed": 1}])
    res = experiment.aggregate(exp)
    assert res["conditions"]["b_machine_feedback"]["std"] is None


# --- CLI ------------------------------------------------------------------


def test_cli_run_uses_given_seeds(exp, monkeypatch):
    seen = []
    monkeypatch.setattr(experiment, "run_machine",
                        lambda seed, exp_dir, model, task_ids=None: seen.append((seed, task_ids)))
    monkeypatch.setattr(experiment, "seeded_model", lambda seed: f"model-{seed}")
    experiment.main(["run", "--seeds", "1", "2", "--tasks", "E01"], exp_dir=exp)
    assert seen == [(1, ["E01"]), (2, ["E01"])]


def test_cli_revise_uses_given_seeds(exp, monkeypatch):
    seen = []
    monkeypatch.setattr(experiment, "run_revisions",
                        lambda seed, exp_dir, model: seen.append(seed))
    monkeypatch.setattr(experiment, "seeded_model", lambda seed: f"model-{seed}")
    experiment.main(["revise", "--seeds", "3"], exp_dir=exp)
    assert seen == [3]


# --- the real task set ----------------------------------------------------


def test_real_task_set_is_complete():
    root = experiment.ROOT / "experiment"
    ids = sorted(p.stem for p in (root / "tasks").glob("E*.json"))
    assert ids == [f"E{i:02d}" for i in range(1, 11)]
    for task_id in ids:
        task = json.loads((root / "tasks" / f"{task_id}.json").read_text())
        for key in ("id", "goal", "target_file", "signature", "requirements",
                    "context", "tests_file", "tests"):
            assert task[key], f"{task_id}: {key} empty"
        assert (root / "hidden" / f"{task_id}.py").exists()
        assert (root / "reference" / task["target_file"]).exists()
