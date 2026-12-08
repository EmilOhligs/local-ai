# CLAUDE.md

Claude plans and reviews, the local model (`qwen2.5-coder:7b` via Ollama) writes the code. Handover only through files; contracts and status in `PLAN.md`.

## Workflow

1. Claude writes `tasks/<id>.json`.
2. Emil starts the run (UI "Start" or `python runner.py run <id>`). The run needs Ollama and a sandbox (`sandbox-exec` on macOS, `bwrap` on Linux); neither works inside the Claude sandbox.
3. Claude reads `reviews/<id>.json`, reviews it following `prompts/review.md` and writes `verdicts/<id>.json`.
4. On REVISE, Emil starts the revision (UI "Start revision"), then step 3 again.

## Writing tasks

- One file, one function, a few lines of code. Anything bigger is split into several tasks.
- Required fields: `id`, `goal`, `target_file`, `signature`, `requirements[]`, `context`, `tests_file`, `tests`. Paths relative to `workspace/`.
- `signature` exactly as it should appear in the code.
- `requirements`: one checkable rule each, including error cases and allowed dependencies.
- `tests`: a complete pytest file that covers every requirement and the edge cases. Only Claude writes tests.
- The model's code must pass `ruff check --isolated --select E4,E7,E9,F` (`runner.RUFF_RULES`).

## Checking reviews

- Only the 5 checkpoints from `prompts/review.md`; the review JSON contains everything needed, `workspace/` does not have to be read.
- On `red`: read `last_error` and `code`, name the cause concretely in `feedback_for_coder` (which input, what is wrong, how to fix it).
- Every error found that the tests do not cover becomes a test in `new_tests`.

## Writing verdicts

- `verdicts/<id>.json` with `task_id`, `verdict`, `issues[]`, `feedback_for_coder` (starts with `FAILED:`), `new_tests`.
- `ACCEPT`: everything met. `REVISE`: fixable, only in revision rounds 0 and 1. `REPLAN`: task cut wrong or the model is stuck; then rewrite the task.
- Never change tests in `workspace/` or the model's code by hand.

## Experiment reviews

- For the experiment (see `EXPERIMENT.md`) the reviews are in `experiment/work/s<seed>/reviews/` on the result branch `experiment/run-<n>`; verdicts go to `experiment/work/s<seed>/verdicts/` on the same branch, one commit, with the reviewing model's version in the commit message.
- Same rules as above. The hidden tests in `experiment/hidden/` are not read before writing a verdict, and `experiment/tasks/` is never changed; `new_tests` only change the copy in `experiment/work/`.
