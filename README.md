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

Share of the ten tasks whose final code passes the hidden tests, mean ± standard deviation over five seeds, from [`experiment/results.json`](experiment/results.json):

| Condition | Passes hidden tests |
|---|---|
| (a) single attempt | 46.0 % ± 8.9 |
| (b) up to three attempts with machine feedback | 48.0 % ± 8.4 |
| (c) as (b), plus review by Claude (up to two rounds) | 92.0 % ± 4.5 |

- In condition (b), 62.0 % of the tasks pass the visible tests: the loop reports more green than is actually correct.
- Machine feedback adds little; reviewer feedback adds a lot. The reviewer's feedback was often close to a full solution, so (c) mostly measures how well the small model carries out a larger model's fix.
- Median model time per attempt on the CPU runner: 71.7 s.

Design, run log, deviations and limitations: [EXPERIMENT.md](EXPERIMENT.md). Related work: [PRIOR_WORK.md](PRIOR_WORK.md).

## Limitations

- Ten small single-function tasks; nothing about larger, multi-file work.
- One local model at one temperature.
- The reviewer is a model as well and can be wrong; all verdicts stay in the repository. Its feedback often contained most of the solution.
- Run times in the experiment come from a GitHub-hosted CPU runner, not from a machine with a GPU.
- The sandbox is a process sandbox, not a container or a virtual machine.

## License

[MIT](LICENSE)
