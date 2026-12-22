"""Lets the local model solve a task (up to 3 attempts) and writes the review.

Also contains parse_answer (answer format), check (machine check in a sandbox),
status (state of a task) and apply_verdict (apply the reviewer's verdict).
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import ollama

ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT / "workspace"
TIMEOUT = 30
MAX_ERROR = 2000
# ruff rules for the model's file: errors, not style. Named explicitly because
# newer ruff versions add import sorting (I001) to the default rules.
RUFF_RULES = "E4,E7,E9,F"
MODEL = "qwen2.5-coder:7b"
OPTIONS = {"temperature": 0.15, "num_ctx": 8192}
MAX_ATTEMPTS = 3
MAX_REVISIONS = 2
STATUS_BY_VERDICT = {
    "ACCEPT": "accepted",
    "REVISE": "revise",
    "REPLAN": "replan",
}
FILE_HEAD = re.compile(r"^<<<FILE (.+?)>>>\n", re.MULTILINE)


def parse_answer(answer: str, target_file: str) -> tuple[str, str]:
    if "```" in answer:
        raise ValueError(
            "The answer contains a Markdown fence (```); return plain code in the FILE block."
        )
    head = FILE_HEAD.search(answer)
    if not head:
        raise ValueError("No '<<<FILE path>>>' block found.")
    if head[1].strip() != target_file:
        raise ValueError(
            f"Wrong path '{head[1].strip()}', expected '{target_file}'."
        )
    code, end, tail = answer[head.end() :].partition("<<<END>>>")
    if not end:
        raise ValueError("The line '<<<END>>>' is missing at the end of the block.")
    if tail.strip():
        raise ValueError(
            "There is more text after '<<<END>>>'; exactly one block and no extra text is allowed."
        )
    if not code.strip():
        raise ValueError("The code in the FILE block is empty.")
    checklist = answer[: head.start()].partition("CHECKLIST:")[2].strip()
    return checklist, code.rstrip() + "\n"


def sandbox_prefix(workspace: Path) -> list[str]:
    """Command prefix that runs a program in the sandbox of this platform.

    Same rules on both: no network, writes only to the workspace and the temp
    folder, nothing readable in the home folder except the project.
    """
    # Resolved paths, because /var is a symlink to /private/var on macOS.
    work = str(workspace.resolve())
    tmp = str(Path(tempfile.gettempdir()).resolve())
    home = str(Path.home().resolve())
    if sys.platform == "darwin":
        return [
            "sandbox-exec",
            "-f", str(ROOT / "sandbox.sb"),
            "-D", f"ROOT={ROOT}",
            "-D", f"WORKSPACE={work}",
            "-D", f"TMPDIR={tmp}",
            "-D", f"HOME={home}",
        ]  # fmt: skip
    if sys.platform.startswith("linux"):
        # Order matters: later mounts cover earlier ones. The home folder is
        # hidden first, then the project comes back read-only, then the
        # workspace and the temp folder become writable. Finally the home
        # folder loses its read permission, so it cannot be listed.
        return [
            "bwrap",
            "--die-with-parent",
            "--unshare-net",
            "--unshare-pid",
            "--ro-bind", "/", "/",
            "--dev", "/dev",
            "--proc", "/proc",
            "--tmpfs", home,
            "--ro-bind", str(ROOT), str(ROOT),
            "--bind", tmp, tmp,
            "--bind", work, work,
            "--chmod", "0111", home,
            "--chdir", work,
        ]  # fmt: skip
    raise RuntimeError(f"No sandbox for platform '{sys.platform}' (macOS or Linux only).")


def sandbox_available() -> bool:
    """True if the sandbox of this platform starts; never raises."""
    try:
        if sys.platform == "darwin":
            probe = ["sandbox-exec", "-p", "(version 1)(allow default)", "true"]
        elif sys.platform.startswith("linux"):
            probe = ["bwrap", "--unshare-net", "--ro-bind", "/", "/", "true"]
        else:
            return False
        if shutil.which(probe[0]) is None:
            return False
        done = subprocess.run(probe, capture_output=True, timeout=10, check=False)
        return done.returncode == 0
    except Exception:  # noqa: BLE001 - any failure means: no usable sandbox
        return False


def check(
    code: str, task: dict, workspace: Path = WORKSPACE, timeout: int = TIMEOUT
) -> tuple[str, str]:
    if not sandbox_available():
        return "red", (
            "No sandbox available: the check needs sandbox-exec (macOS) "
            "or bwrap (Linux) and runs nothing without it."
        )
    workspace.mkdir(parents=True, exist_ok=True)
    (workspace / task["target_file"]).write_text(code)
    (workspace / task["tests_file"]).write_text(task["tests"])
    sandbox = sandbox_prefix(workspace)
    # ruff checks only the model's file; the tests are not the model's code.
    steps = [
        [
            sys.executable, "-m", "ruff", "check", "--isolated", "--no-cache",
            "--select", RUFF_RULES, task["target_file"],
        ],
        [
            sys.executable, "-m", "pytest", "-q", "-x", "--tb=short",
            "-p", "no:cacheprovider", "--rootdir", str(workspace),
            task["tests_file"],
        ],
    ]  # fmt: skip
    for step in steps:
        try:
            done = subprocess.run(
                sandbox + step,
                cwd=workspace,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return "red", f"Time limit of {timeout} s exceeded"
        if done.returncode != 0:
            output = done.stdout + done.stderr
            if "sandbox_apply" in output:
                return "red", "sandbox-exec could not start: " + output
            return "red", output.strip()[:MAX_ERROR]
    return "green", ""


def ask_model(messages: list[dict]) -> str:
    reply = ollama.chat(model=MODEL, messages=messages, options=OPTIONS)
    return reply["message"]["content"]


def task_message(task: dict) -> str:
    requirements = "\n".join(f"- {r}" for r in task["requirements"])
    return (
        f"# Goal\n{task['goal']}\n\n"
        f"# Target file\n{task['target_file']} (header line: <<<FILE {task['target_file']}>>>)\n\n"
        f"# Signature\n{task['signature']}\n\n"
        f"# Requirements\n{requirements}\n\n"
        f"# Context\n{task['context']}\n\n"
        f"# Tests\n{task['tests']}"
    )


def run_task(
    task_id: str,
    model=ask_model,
    base: Path = ROOT,
    feedback: str = "",
    revision: int = 0,
) -> dict:
    task = json.loads((base / "tasks" / f"{task_id}.json").read_text())
    (base / "runs").mkdir(parents=True, exist_ok=True)
    (base / "reviews").mkdir(parents=True, exist_ok=True)
    lock = base / "runs" / f"{task_id}.lock"
    try:
        lock.touch(exist_ok=False)
    except FileExistsError:
        raise RuntimeError(f"Task {task_id} is already running ({lock}).") from None
    try:
        first = task_message(task)
        if feedback:
            first += "\n\n# Feedback on the last version\n" + feedback
        messages = [
            {"role": "system", "content": (ROOT / "prompts" / "coder.txt").read_text()},
            {"role": "user", "content": first},
        ]
        for attempt in range(1, MAX_ATTEMPTS + 1):
            start = time.monotonic()
            answer = model(messages)
            try:
                checklist, code = parse_answer(answer, task["target_file"])
            except ValueError as parse_error:
                checklist = code = ""
                result, error = "red", str(parse_error)
            else:
                result, error = check(code, task, base / "workspace")
            line = f"Attempt {attempt}: {result} in {time.monotonic() - start:.1f} s"
            if error:
                line += f": {error.splitlines()[0]}"
            with (base / "runs" / f"{task_id}.log").open("a") as log:
                log.write(line + "\n")
            if result == "green":
                break
            messages += [
                {"role": "assistant", "content": answer},
                {"role": "user", "content": f"FAILED: {error}"},
            ]
    finally:
        lock.unlink()
    review = {
        "task_id": task_id,
        "task": task,
        "attempts": attempt,
        "machine_result": result,
        "last_error": error,
        "checklist": checklist,
        "code": code,
        "revision": revision,
    }
    path = base / "reviews" / f"{task_id}.json"
    path.write_text(json.dumps(review, indent=2, ensure_ascii=False))
    archive_verdict(task_id, base)
    return review


def archive_verdict(task_id: str, base: Path) -> None:
    """Move a verdict on earlier code aside, so that the new run counts as unreviewed."""
    folder = base / "verdicts"
    verdict = folder / f"{task_id}.json"
    if not verdict.exists():
        return
    number = 1
    while (archived := folder / f"{task_id}.old{number}.json").exists():
        number += 1
    verdict.rename(archived)


def status(task_id: str, base: Path = ROOT) -> str:
    if (base / "runs" / f"{task_id}.lock").exists():
        return "running"
    verdict = base / "verdicts" / f"{task_id}.json"
    if verdict.exists():
        return STATUS_BY_VERDICT[json.loads(verdict.read_text())["verdict"]]
    if (base / "reviews" / f"{task_id}.json").exists():
        return "in review"
    return "open"


def apply_verdict(task_id: str, model=ask_model, base: Path = ROOT):
    verdict_path = base / "verdicts" / f"{task_id}.json"
    verdict = json.loads(verdict_path.read_text())
    review = json.loads((base / "reviews" / f"{task_id}.json").read_text())
    if verdict["task_id"] != task_id:
        raise ValueError(
            f"The verdict belongs to {verdict['task_id']}, not to {task_id}."
        )
    if verdict["verdict"] not in STATUS_BY_VERDICT:
        raise ValueError(
            f"Unknown verdict '{verdict['verdict']}'; allowed: {', '.join(STATUS_BY_VERDICT)}."
        )
    if verdict["verdict"] != "REVISE":
        return None
    if review["revision"] >= MAX_REVISIONS:
        raise ValueError(
            f"At most {MAX_REVISIONS} REVISE rounds; now ACCEPT or REPLAN."
        )
    if not verdict["feedback_for_coder"].startswith("FAILED:"):
        raise ValueError("feedback_for_coder must start with 'FAILED:'.")
    new_tests = verdict.get("new_tests") or ""
    if new_tests.strip():
        task_path = base / "tasks" / f"{task_id}.json"
        task = json.loads(task_path.read_text())
        task["tests"] += "\n\n" + new_tests
        task_path.write_text(json.dumps(task, indent=2, ensure_ascii=False))
    verdict_path.rename(base / "verdicts" / f"{task_id}.r{review['revision']}.json")
    return run_task(
        task_id,
        model=model,
        base=base,
        feedback=f"# Previous code\n{review['code']}\n\n{verdict['feedback_for_coder']}",
        revision=review["revision"] + 1,
    )


def main(argv=None, base: Path = ROOT):
    parser = argparse.ArgumentParser(prog="runner")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status")
    run = commands.add_parser("run")
    target = run.add_mutually_exclusive_group(required=True)
    target.add_argument("task_id", nargs="?")
    target.add_argument("--all", action="store_true")
    args = parser.parse_args(argv)
    if args.command == "status":
        for path in sorted((base / "tasks").glob("T*.json")):
            print(f"{path.stem}: {status(path.stem, base=base)}")
        return
    if args.all:
        ids = [
            p.stem
            for p in sorted((base / "tasks").glob("T*.json"))
            if not (base / "reviews" / f"{p.stem}.json").exists()
        ]
    else:
        ids = [args.task_id]
    for task_id in ids:
        review = run_task(task_id, base=base)
        if isinstance(review, dict):
            print(
                f"{task_id}: {review['machine_result']} after {review['attempts']} attempt(s)"
            )


if __name__ == "__main__":
    main()
