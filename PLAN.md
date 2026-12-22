# Implementation plan local-ai

Claude plans and reviews, a local model (Ollama) writes the code. A Streamlit UI drives the pipeline and offers a free chat with the local model.

## Architecture in one picture

```
Claude (planner) ──tasks/T01.json──▶ runner.py ──▶ Ollama (qwen2.5-coder:7b)
                                       │
                         Stage 1: machine (free)
                         format · ruff · pytest, up to 3 attempts
                                       │
                         reviews/T01.json ──▶ Claude (reviewer)
                                       │
                         verdicts/T01.json: ACCEPT | REVISE | REPLAN
```

The UI (`app.py`) reads and writes the same folders. The folders are the database.

## Decisions

- **Python 3.11** in a `.venv` (the system default is 3.10, 3.11 is installed).
- **Coder model:** `qwen2.5-coder:7b`, temperature 0.15, `num_ctx` 8192.
- **Coder output format:** delimiters `<<<FILE path>>> … <<<END>>>`, no JSON for code.
- **Only Claude writes tests.** The local model never changes tests.
- **Two-stage check:** machine first; Claude only sees green code or red three times.
- **At most 2 REVISE rounds** per task, then ACCEPT or REPLAN.
- **Every error from a review becomes a test** (`new_tests` in the verdict).
- **Handover to Claude through files**, no API: directly in Claude Code, in the desktop app via the copy button.
- **Dependencies:** `ollama` (official Python client), `streamlit`, `pytest`, `ruff`. Otherwise the standard library.
- **Everything stays local:** Ollama only on `127.0.0.1`, cloud off (`OLLAMA_NO_CLOUD=1`), Streamlit only on `localhost`.
- **The model's code runs isolated:** `ruff` and `pytest` run under `sandbox-exec` (built into macOS) with `sandbox.sb`, or under `bwrap` (bubblewrap) on Linux: no network, writes only to `workspace/` and `$TMPDIR`, no reading in the home folder outside the project. A container (Docker/Colima) would be stronger, but is not installed and needs more memory.

## Project structure (target)

```
local-ai/
├── app.py              # Streamlit UI: chat, tasks, review
├── runner.py           # Ollama call, parser, check, retry, verdicts
├── sandbox.sb          # sandbox-exec profile for the machine check
├── .streamlit/config.toml  # server.address = "localhost"
├── prompts/
│   ├── coder.txt       # engineering prompt for the local model
│   ├── review.md       # review instructions for Claude
│   └── general.txt     # further chat presets
├── tasks/              # T01.json …      (written by Claude)
├── reviews/            # T01.json …      (written by the runner)
├── verdicts/           # T01.json …      (written by Claude)
├── runs/               # T01.log …       (log per attempt, with run time)
├── workspace/          # code the local model works on
├── tests/              # tests for runner.py and app.py
├── CLAUDE.md           # working instructions for Claude Code in this repo
└── requirements.txt
```

## File contracts

**Task** (`tasks/T01.json`, written by Claude): `id`, `goal`, `target_file`, `signature`, `requirements[]`, `context`, `tests_file`, `tests`.

**Review** (`reviews/T01.json`, written by the runner): `task_id`, `task`, `attempts`, `machine_result` (`green`|`red`), `last_error`, `checklist`, `code`, `revision` (0–2).

**Verdict** (`verdicts/T01.json`, written by Claude): `task_id`, `verdict` (`ACCEPT`|`REVISE`|`REPLAN`), `issues[]`, `feedback_for_coder` (starts with `FAILED:`), `new_tests`.

The **status** of a task is derived only from the files present:

| Files present | Status |
|---|---|
| task only | open |
| run active (lock file `runs/T01.lock`) | running |
| review, no verdict | in review |
| verdict ACCEPT | accepted |
| verdict REVISE, new run not started | revise |
| verdict REPLAN | replan |

A new run moves an existing verdict to `verdicts/T01.old1.json` (then `old2`, …), so the task is back in review.

## Steps

Every code step starts with a red test (tdd-guard). No test calls the real Ollama; the model call is replaced. The real model only comes in step 9.

### 0. Setup (Emil, once)
- Install Ollama (`brew install ollama`), regularly `brew upgrade ollama`.
- Start without cloud: `OLLAMA_NO_CLOUD=1 ollama serve` (or as a service: `launchctl setenv OLLAMA_NO_CLOUD 1`, then `brew services start ollama`; repeat the `setenv` after every restart of the Mac). Never set `OLLAMA_HOST` to `0.0.0.0`.
- `ollama pull qwen2.5-coder:7b`
- `.venv` with `python3.11 -m venv .venv` (not the Python 3.15 from Homebrew), install `requirements.txt`.
- **Done when:** `ollama list` shows the model, the server log reports `Ollama cloud disabled: true` and `pytest` runs in the venv.

### 1. Scaffold and contracts
- `requirements.txt`, `.gitignore` (`.venv`, `runs/`, `__pycache__`), folders with `.gitkeep`.
- `.streamlit/config.toml` with `server.address = "localhost"` (otherwise Streamlit listens on all addresses, including the Wi-Fi).
- `prompts/coder.txt` (engineering prompt), `prompts/review.md` (review instructions with the 5 checkpoints and the verdict format).
- Example task `tasks/T00.json` (parse_duration).
- **Done when:** the example task is valid JSON with all required fields.

### 2. Parse the answer (`runner.parse_answer`)
- Reads the checklist and file blocks from the model's answer.
- Errors on: missing block, wrong path (≠ `target_file`), Markdown fences, empty content, text after `<<<END>>>`.
- **Done when:** tests for a valid answer and every kind of error are green.

### 3. Machine check (`runner.check`)
- Writes code and tests to `workspace/`, runs `ruff check` and `pytest` with a time limit under `sandbox-exec -f sandbox.sb`.
- Returns `green` or `red` plus the shortened first error message.
- **Done when:** tests with good, broken and endlessly running code are green, and code that tries to reach the network, write outside `workspace/` or read `~/.ssh` turns `red`.

### 4. Retry loop and review (`runner.run_task`)
- Build the prompt, call the model, parse, check; on red send back `FAILED: <error>`, at most 3 attempts.
- Writes `reviews/T01.json` and `runs/T01.log` (with run time per attempt), sets and removes `runs/T01.lock`.
- CLI: `python runner.py run T01` and `python runner.py run --all`.
- **Done when:** tests with a replaced model (green on the 1st attempt, green on the 3rd, red three times) are green.

### 5. Process verdicts (`runner.apply_verdict`) and status (`runner.status`)
- ACCEPT: nothing more. REVISE: append `new_tests` to the tests, restart the run with `feedback_for_coder`, increase `revision`. After 2 rounds no further REVISE run. REPLAN: start nothing.
- `status(task_id)` following the table above; `python runner.py status` lists all.
- **Done when:** tests for all three verdicts, the REVISE limit and every status row are green.

### 6. UI: chat page
- Model choice from `ollama.list()`, preset from `prompts/*.txt`, file upload as context, streamed answer.
- **Done when:** test with `streamlit.testing` (AppTest) and a replaced model is green; checked once by hand in the browser.

### 7. UI: tasks page
- Table of all tasks with status, buttons "Start" and "Start all open", log and code per task.
- **Done when:** AppTest green (status is shown, Start calls `run_task`).

### 8. UI: review page
- Shows open reviews, a "copy review prompt" button (from `prompts/review.md` + review), shows verdicts; accepting or rejecting by hand writes a verdict.
- **Done when:** AppTest green.

### 9. Claude Code connection and real run
- `CLAUDE.md`: how Claude writes tasks (small, signature, tests), checks reviews and writes verdicts.
- End to end with the real model: T00 until ACCEPT; record run time and attempts.
- **Done when:** T00 runs through, measurements are in the README.

Result of the first end-to-end run with the real model, 2026-10-25, MacBook Air M1 16 GB, `qwen2.5-coder:7b`, temperature 0.15:

| Task | Round | Attempts | Result | Time per attempt |
|---|---|---|---|---|
| T00 `parse_duration` | 0 | 3 | red | 70.6 s, 59.2 s, 67.5 s |
| T00 `parse_duration` | 1 (REVISE) | 1 | green, ACCEPT | 74.3 s |

- Total: 4 attempts, 1 REVISE round, 271.6 s model time.
- Round 0: once a wrong file path (placeholder copied, fixed in the prompt since), twice every unit treated as mandatory.
- Round 1 passed on the first attempt after a concrete hint in the verdict (`re.fullmatch` with optional groups).
- The T00 task, review and verdicts were translated from German for publication, including the model's checklist; the originals are in the Git history.

## Risks

- **The local model produces code that pytest runs.** Runs under `sandbox-exec` (no network, writes only to `workspace/`), with a time limit. Apple lists `sandbox-exec` as deprecated; if it goes away, a container (Colima with `--network none`).
- **Prompts leave the machine** if a cloud model is chosen. Hence `OLLAMA_NO_CLOUD=1`; the model choice in the UI only shows local models.
- **UI visible on the Wi-Fi** if Streamlit listens on all addresses. Hence `server.address = "localhost"`.
- `~/.ollama/id_ed25519` is Ollama's key for ollama.com: do not share it, never put it in the repo.
- **Memory:** model (~5 GB) plus Streamlit plus browser fit in 16 GB; load only one model at a time.
- **Pro quota:** planning and reviewing use it. Hence Claude only sees green code or red three times.

## Left out on purpose

RAG, several local models in parallel, Claude API connection, multi-file tasks. Comes only once step 9 works and there is a need.
