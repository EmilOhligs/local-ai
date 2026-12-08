# local-ai

A small local coding model writes the code, a larger model plans and reviews it. Claude writes small, fully specified tasks with tests; `qwen2.5-coder:7b`, running locally via Ollama, writes the code; a sandboxed machine check runs `ruff` and `pytest`; Claude reviews what passes, or what fails three times. The question behind it, measured in [EXPERIMENT.md](EXPERIMENT.md): does such a checking loop make a small local model reliable?

## How it works

```
Claude (planner) ──tasks/T01.json──▶ runner.py ──▶ Ollama (qwen2.5-coder:7b)
                                       │
                         Stage 1: machine check, up to 3 attempts
                         answer format · ruff · pytest, in a sandbox
                                       │
                         reviews/T01.json ──▶ Claude (reviewer)
                                       │
                         verdicts/T01.json: ACCEPT | REVISE | REPLAN
```

- **Files are the interface.** Tasks, reviews and verdicts are JSON files; there is no API key and no server between the two models. Contracts and status rules are in [PLAN.md](PLAN.md), the reviewer's instructions in [CLAUDE.md](CLAUDE.md) and [prompts/review.md](prompts/review.md).
- **Machine feedback first.** `runner.py` sends the task to the local model, parses its answer, and runs the checks. A failure goes back to the model as `FAILED: <error>`, up to three attempts.
- **Review second.** The reviewer sees only green code or three red attempts. `REVISE` sends concrete feedback and new tests back to the model, at most twice per task.
- **The model's code is sandboxed.** No network, writes only to the workspace and the temp folder, the home folder hidden except the project: `sandbox-exec` with [sandbox.sb](sandbox.sb) on macOS, `bwrap` (bubblewrap) on Linux.
- **A Streamlit UI** (`app.py`) shows tasks, logs, reviews and verdicts, and offers a plain chat with the local model.

## Quick start

Requirements: Python 3.11 or newer, [Ollama](https://ollama.com), and `sandbox-exec` (macOS) or `bwrap` (Linux).

```bash
ollama pull qwen2.5-coder:7b
OLLAMA_NO_CLOUD=1 ollama serve
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest
.venv/bin/python runner.py run T00
.venv/bin/python runner.py status
.venv/bin/streamlit run app.py
```

The experiment runs on GitHub Actions; see [EXPERIMENT.md](EXPERIMENT.md#setup-github-actions).

## Results

Not run yet. The design is pre-registered in [EXPERIMENT.md](EXPERIMENT.md); every number here will come from `experiment/results.json`.

## Limitations

- Ten small single-function tasks; nothing about larger, multi-file work.
- One local model at one temperature.
- The reviewer is a model as well and can be wrong; all verdicts stay in the repository.
- Run times in the experiment come from a GitHub-hosted CPU runner, not from a machine with a GPU.
- The sandbox is a process sandbox, not a container or a virtual machine.

## License

[MIT](LICENSE)
