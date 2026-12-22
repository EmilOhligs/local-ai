# local-ai

A small local coding model writes the code, a larger model plans and reviews it. Claude writes small, fully specified tasks with tests; `qwen2.5-coder:7b`, running locally via Ollama, writes the code; a sandboxed machine check runs `ruff` and `pytest`; Claude reviews what passes, or what fails three times. The question behind it, measured in [EXPERIMENT.md](EXPERIMENT.md): does such a checking loop make a small local model reliable?

## How it works

Each task goes through two checks in a row: an automatic machine check, then a review by Claude that can send the task back to the local model and through the machine check again.

```
Claude (planner) writes tasks/T01.json
        │
        ▼
Machine check: runner.py, up to 3 attempts
  qwen2.5-coder:7b writes the code ──▶ answer format · ruff · pytest (sandbox)
        ▲                                        │
        └──────── red: "FAILED: <error>" ────────┘
        │
        │ green, or red after 3 attempts
        ▼
reviews/T01.json ──▶ Review: Claude (reviewer) ──▶ verdicts/T01.json
                                                     │
        ┌────────────────────────────────────────────┤
        │                                            │
     REVISE: feedback + new tests            ACCEPT: done
     back to the model (max. 2 times)        REPLAN: task is rewritten
```

- **Machine check.** `runner.py` sends the task to the local model, parses its answer and runs the checks in a sandbox. The local model does not judge its own code: a script does. A failure goes back to the model as `FAILED: <error>`, up to three attempts. Then the result goes to review, green or red.
- **Review.** Claude reads the review file (task, code, last error, attempts) and decides. `REVISE` sends concrete feedback and new tests back to the model; the revised code goes through the machine check again, with up to three new attempts, and is reviewed again. A task gets at most two `REVISE` rounds.
- **Files are the interface.** Tasks, reviews and verdicts are JSON files; there is no API key and no server between the two models. Contracts and status rules are in [PLAN.md](PLAN.md), the reviewer's instructions in [CLAUDE.md](CLAUDE.md) and [prompts/review.md](prompts/review.md).
- **The experiment measures what each check adds.** Condition (a) is the first attempt only, condition (b) is the machine check with up to three attempts, condition (c) is the machine check plus the review; see [Results](#results). In [EXPERIMENT.md](EXPERIMENT.md) and the workflow, "stage" means something else: a phase of the experiment (`machine` or `revise`).
- **The model's code is sandboxed.** No network, writes only to the workspace and the temp folder, the home folder hidden except the project: `sandbox-exec` with [sandbox.sb](sandbox.sb) on macOS, `bwrap` (bubblewrap) on Linux.
- **A Streamlit UI** (`app.py`) shows tasks, logs, reviews and verdicts, and offers a plain chat with the local model.

## Quick start

Requirements: Python 3.11 or newer, [Ollama](https://ollama.com), and `sandbox-exec` (macOS) or `bwrap` (Linux).

Start the Ollama server in its own terminal and leave it running (skip this if the Ollama app is already running):

```bash
OLLAMA_NO_CLOUD=1 ollama serve
```

Then, in a second terminal, from the project folder:

```bash
ollama pull qwen2.5-coder:7b
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest
.venv/bin/python runner.py run T00
.venv/bin/python runner.py status
.venv/bin/streamlit run app.py
```

The experiment runs on GitHub Actions; see [EXPERIMENT.md](EXPERIMENT.md#setup-github-actions).

## Tasks

The experiment uses ten small, fully specified tasks from finance and legal back-office work, written for it rather than taken from a public benchmark. Each asks for one function in one file; the full task, with requirements and visible tests, is in [`experiment/tasks/`](experiment/tasks/). The last three columns are the conditions described under [Results](#results): the share of the five seeds in which the final code passes the hidden tests, from [`experiment/results.json`](experiment/results.json).

| Task | Function | Goal | (a) | (b) | (c) |
|---|---|---|---|---|---|
| [E01](https://github.com/EmilOhligs/local-ai/blob/main/experiment/tasks/E01.json) | `iban_is_valid` | Check whether an IBAN is valid. | 0.4 | 0.4 | 1.0 |
| [E02](https://github.com/EmilOhligs/local-ai/blob/main/experiment/tasks/E02.json) | `isin_is_valid` | Check whether an ISIN (securities identification number) is valid. | 0.0 | 0.0 | 0.2 |
| [E03](https://github.com/EmilOhligs/local-ai/blob/main/experiment/tasks/E03.json) | `parse_amount` | Parse an amount written in German notation into a Decimal. | 0.0 | 0.0 | 1.0 |
| [E04](https://github.com/EmilOhligs/local-ai/blob/main/experiment/tasks/E04.json) | `round_cents` | Round a Decimal amount to cents using banker's rounding. | 1.0 | 1.0 | 1.0 |
| [E05](https://github.com/EmilOhligs/local-ai/blob/main/experiment/tasks/E05.json) | `add_business_days` | Add a number of business days to a date. | 0.0 | 0.2 | 1.0 |
| [E06](https://github.com/EmilOhligs/local-ai/blob/main/experiment/tasks/E06.json) | `days_30e_360` | Count days between two dates under the 30E/360 convention. | 1.0 | 1.0 | 1.0 |
| [E07](https://github.com/EmilOhligs/local-ai/blob/main/experiment/tasks/E07.json) | `monthly_payment` | Compute the monthly payment of an annuity loan. | 0.8 | 0.8 | 1.0 |
| [E08](https://github.com/EmilOhligs/local-ai/blob/main/experiment/tasks/E08.json) | `split_gross` | Split a gross amount into net amount and VAT. | 1.0 | 1.0 | 1.0 |
| [E09](https://github.com/EmilOhligs/local-ai/blob/main/experiment/tasks/E09.json) | `redact_emails` | Replace e-mail addresses in a text by a placeholder. | 0.4 | 0.4 | 1.0 |
| [E10](https://github.com/EmilOhligs/local-ai/blob/main/experiment/tasks/E10.json) | `parse_german_date` | Parse a date written in German notation. | 0.0 | 0.0 | 1.0 |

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
