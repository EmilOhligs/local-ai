"""Runs the experiment: the fixed task set under several seeds, scored by hidden tests.

Stage 1 (run) lets the local model solve experiment/tasks/E*.json once per seed
with machine feedback. Stage 2 (revise) applies the reviewer's verdicts from
experiment/work/s<seed>/verdicts/. Every run appends one record to
experiment/work/runs.jsonl; results aggregates those records into
experiment/results.json. The hidden tests in experiment/hidden/ only go to the
machine check, never to the model.
"""

import argparse
import json
import shutil
import statistics
import time
from datetime import UTC, datetime
from pathlib import Path

import runner

ROOT = runner.ROOT
EXP_DIR = ROOT / "experiment"


def seeded_model(seed: int, chat=None):
    """The local model with the fixed runner settings plus an Ollama seed."""

    def ask(messages: list[dict]) -> str:
        send = chat or runner.ollama.chat
        reply = send(
            model=runner.MODEL,
            messages=messages,
            options={**runner.OPTIONS, "seed": seed},
        )
        return reply["message"]["content"]

    return ask


class Timed:
    """Wraps a model; keeps every answer and the seconds each call took."""

    def __init__(self, model):
        self.model = model
        self.answers = []
        self.seconds = []

    def __call__(self, messages):
        start = time.monotonic()
        answer = self.model(messages)
        self.seconds.append(round(time.monotonic() - start, 2))
        self.answers.append(answer)
        return answer


def read_records(exp_dir: Path = EXP_DIR) -> list[dict]:
    path = exp_dir / "work" / "runs.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line]


def append_record(exp_dir: Path, record: dict) -> None:
    path = exp_dir / "work" / "runs.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def hidden_result(code: str, task_id: str, task: dict, exp_dir: Path, base: Path) -> str:
    """Machine check of the code against the hidden tests, in its own workspace."""
    if not code:
        return "red"
    hidden = {
        **task,
        "tests_file": f"test_hidden_{task_id.lower()}.py",
        "tests": (exp_dir / "hidden" / f"{task_id}.py").read_text(),
    }
    result, _ = runner.check(code, hidden, base / "hidden_workspace")
    return result


def score(review: dict, timed: Timed, seed: int, stage: str, exp_dir: Path, base: Path) -> dict:
    task_id, task = review["task_id"], review["task"]
    final_hidden = hidden_result(review["code"], task_id, task, exp_dir, base)
    if review["attempts"] == 1:
        first_visible, first_hidden = review["machine_result"], final_hidden
    else:
        first_visible = "red"
        try:
            _, first_code = runner.parse_answer(timed.answers[0], task["target_file"])
        except ValueError:
            first_code = ""
        first_hidden = hidden_result(first_code, task_id, task, exp_dir, base)
    return {
        "task_id": task_id,
        "seed": seed,
        "stage": stage,
        "revision": review["revision"],
        "attempts": review["attempts"],
        "machine_result": review["machine_result"],
        "first_attempt_visible": first_visible,
        "first_attempt_hidden": first_hidden,
        "final_hidden": final_hidden,
        "seconds": timed.seconds,
        "model": runner.MODEL,
        "finished_at": datetime.now(UTC).isoformat(timespec="seconds"),
    }


def run_machine(seed: int, exp_dir: Path = EXP_DIR, model=None, task_ids=None) -> None:
    """Stage 1: each task once for this seed; tasks already run are skipped."""
    ids = task_ids or sorted(p.stem for p in (exp_dir / "tasks").glob("E*.json"))
    missing = [i for i in ids if not (exp_dir / "hidden" / f"{i}.py").exists()]
    if missing:
        raise FileNotFoundError(f"Hidden tests missing for: {', '.join(missing)}")
    model = model or seeded_model(seed)
    base = exp_dir / "work" / f"s{seed}"
    done = {
        r["task_id"]
        for r in read_records(exp_dir)
        if r["seed"] == seed and r["stage"] == "machine"
    }
    for task_id in ids:
        if task_id in done:
            continue
        # The runner works on a copy, so experiment/tasks stays unchanged.
        (base / "tasks").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(exp_dir / "tasks" / f"{task_id}.json", base / "tasks" / f"{task_id}.json")
        timed = Timed(model)
        review = runner.run_task(task_id, model=timed, base=base)
        append_record(exp_dir, score(review, timed, seed, "machine", exp_dir, base))


def run_revisions(seed: int, exp_dir: Path = EXP_DIR, model=None) -> None:
    """Stage 2: apply each open verdict of this seed and record the outcome."""
    model = model or seeded_model(seed)
    base = exp_dir / "work" / f"s{seed}"
    last = {r["task_id"]: r for r in read_records(exp_dir) if r["seed"] == seed}
    for path in sorted((base / "verdicts").glob("E*.json")):
        task_id = path.stem
        if "." in task_id:  # E01.r0.json: a verdict that was already applied
            continue
        if task_id not in last:
            raise ValueError(f"Verdict for {task_id} (seed {seed}) without a run.")
        kind = json.loads(path.read_text())["verdict"]
        previous = last[task_id]
        if kind != "REVISE":
            if previous["stage"] == "verdict" and previous.get("verdict") == kind:
                continue
            runner.apply_verdict(task_id, model=model, base=base)  # validates, runs nothing
            record = {**previous, "stage": "verdict", "verdict": kind, "seconds": []}
        else:
            timed = Timed(model)
            review = runner.apply_verdict(task_id, model=timed, base=base)
            record = {**score(review, timed, seed, "revision", exp_dir, base), "verdict": kind}
        append_record(exp_dir, record)
        last[task_id] = record


def condition(rows_by_seed: dict, field: str) -> dict:
    per_seed = {
        str(seed): sum(r[field] == "green" for r in rows) / len(rows)
        for seed, rows in sorted(rows_by_seed.items())
        if rows
    }
    values = list(per_seed.values())
    return {
        "seeds": sorted(int(s) for s in per_seed),
        "per_seed": per_seed,
        "mean": statistics.mean(values) if values else None,
        "std": statistics.stdev(values) if len(values) > 1 else None,
    }


def aggregate(exp_dir: Path = EXP_DIR) -> dict:
    records = read_records(exp_dir)
    machine = {(r["seed"], r["task_id"]): r for r in records if r["stage"] == "machine"}
    last = {(r["seed"], r["task_id"]): r for r in records}
    seeds = sorted({seed for seed, _ in machine})
    tasks = sorted({task for _, task in machine})
    by_seed = {s: [machine[s, t] for t in tasks if (s, t) in machine] for s in seeds}
    reviewed = sorted({r["seed"] for r in records if "verdict" in r})
    last_by_seed = {s: [last[s, t] for t in tasks if (s, t) in last] for s in reviewed}

    c = condition(last_by_seed, "final_hidden")
    c["complete"] = bool(reviewed) and all(
        "verdict" in r for rows in last_by_seed.values() for r in rows
    )
    seconds = [s for r in machine.values() for s in r["seconds"]]

    def share(rows, field):
        return sum(r[field] == "green" for r in rows) / len(rows) if rows else None

    per_task = {
        t: {
            "a_single_attempt": share([r for (_, k), r in machine.items() if k == t], "first_attempt_hidden"),
            "b_machine_feedback": share([r for (_, k), r in machine.items() if k == t], "final_hidden"),
            "c_with_reviewer": share([last[s, t] for s in reviewed if (s, t) in last], "final_hidden"),
        }
        for t in tasks
    }
    return {
        "model": runner.MODEL,
        "options": runner.OPTIONS,
        "seeds": seeds,
        "n_tasks": len(tasks),
        "tasks_per_seed": {str(s): len(rows) for s, rows in by_seed.items()},
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "conditions": {
            "a_single_attempt": condition(by_seed, "first_attempt_hidden"),
            "b_machine_feedback": condition(by_seed, "final_hidden"),
            "c_with_reviewer": c,
        },
        "secondary": {
            "b_visible_green": condition(by_seed, "machine_result")["mean"],
            "mean_attempts": statistics.mean(r["attempts"] for r in machine.values()) if machine else None,
            "median_seconds_per_attempt": statistics.median(seconds) if seconds else None,
        },
        "per_task": per_task,
    }


def main(argv=None, exp_dir: Path = EXP_DIR) -> None:
    parser = argparse.ArgumentParser(prog="experiment")
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="stage 1: machine runs")
    run.add_argument("--seeds", type=int, nargs="+", required=True)
    run.add_argument("--tasks", nargs="+")
    revise = commands.add_parser("revise", help="stage 2: apply verdicts")
    revise.add_argument("--seeds", type=int, nargs="+", required=True)
    commands.add_parser("results", help="write experiment/results.json")
    args = parser.parse_args(argv)
    if args.command == "run":
        for seed in args.seeds:
            run_machine(seed=seed, exp_dir=exp_dir, model=seeded_model(seed), task_ids=args.tasks)
    elif args.command == "revise":
        for seed in args.seeds:
            run_revisions(seed=seed, exp_dir=exp_dir, model=seeded_model(seed))
    else:
        path = exp_dir / "results.json"
        path.write_text(json.dumps(aggregate(exp_dir), indent=2) + "\n")
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
