# Experiment: does a checking loop make a small local coding model reliable?

Status: **complete** (runs 1 to 8, 2026-12-08 to 2026-12-10). This file was written before the first run and extended after each stage. Changes after the first run are listed under *Deviations*, never edited in silently.

## Question

How often does `qwen2.5-coder:7b`, running locally, solve a small, fully specified coding task correctly:

- (a) in a single attempt,
- (b) with up to three attempts that receive the machine check's error message (`FAILED: …`),
- (c) as in (b), plus a review by a larger model (Claude) that may send the task back up to two times with concrete feedback?

"Correctly" means the code passes a set of **hidden tests** that the local model never sees. The visible tests in the task are what the loop optimises against; the hidden tests measure whether the result is actually right.

## Design

### Tasks

Ten tasks, `experiment/tasks/E01.json` to `E10.json`. Each asks for one function in one file. The tasks are small utility functions from finance and legal back-office work, written for this experiment rather than taken from a public benchmark, to reduce the chance that the model has seen them in training.

| ID | Function | Domain |
|---|---|---|
| E01 | `iban_is_valid` | payment data |
| E02 | `isin_is_valid` | securities identifiers |
| E03 | `parse_amount` | German invoice amounts |
| E04 | `round_cents` | banker's rounding |
| E05 | `add_business_days` | deadlines |
| E06 | `days_30e_360` | bond day count |
| E07 | `monthly_payment` | annuity loans |
| E08 | `split_gross` | VAT on invoices |
| E09 | `redact_emails` | removing personal data |
| E10 | `parse_german_date` | contract dates |

### Tests

- **Visible tests** (`tests` field of each task): a few cases, shown to the model as part of the task.
- **Hidden tests** (`experiment/hidden/E01.py` …): more cases, including edge cases. Every hidden case follows from a requirement written in the task; no hidden test checks anything the task does not state.
- **Reference solutions** (`experiment/reference/`): one per task. Before the first run, each reference solution passes `ruff check --isolated --select E4,E7,E9,F` and both test sets.

### Conditions

| Condition | What happens | Source in the data |
|---|---|---|
| (a) single attempt | first answer only | attempt 1 of the stage-1 run |
| (b) machine feedback | up to 3 attempts, each failure fed back | final code of the stage-1 run |
| (c) with reviewer | (b), then Claude reviews; REVISE sends it back (max. 2 rounds) | last record after stage 2 |

(a) needs no separate run: it is the first attempt of (b), scored separately.

### Settings

- Model `qwen2.5-coder:7b` via Ollama, version pinned in the workflow; the model digest is recorded with each run.
- Temperature 0.15, context 8,192 tokens, as in `runner.py`.
- Python packages pinned in `requirements.txt` (among them `ruff==0.17.6`), so the rules for "green" cannot change between runs. The machine check lints only the model's file, with the rules named explicitly (`--select E4,E7,E9,F`: syntax errors, undefined names, unused imports and variables; see Deviations); the visible and hidden tests are not linted.
- Seeds 1 to 5 (Ollama option `seed`). Conditions (a) and (b) use all five seeds. Condition (c) uses seed 1 only, because every review costs a manual reviewer step; this is a limitation, not a result. (Extended to all five seeds, see Deviation 5.)
- Reviewer: Claude, following `prompts/review.md` and `CLAUDE.md`. The model version used is recorded in each verdict commit.

### Metrics

- Primary: share of tasks whose final code passes the hidden tests, per seed; reported as mean and standard deviation over seeds.
- Secondary: share passing the visible tests; attempts until green; model time per attempt.
- Model time is measured on a GitHub-hosted CPU runner. It is not comparable to a laptop with a GPU.

## Setup: GitHub Actions

The experiment runs on a GitHub-hosted Linux runner, so nothing has to be installed locally.

1. Workflow file: `.github/workflows/experiment.yml`. It starts **only by hand** (`workflow_dispatch`), never on push.
2. What the workflow does, in order:
   1. check out the repository, set up Python, install `requirements.txt`;
   2. install `bubblewrap` (the Linux sandbox for the model's code);
   3. install Ollama at a pinned version and start it with `OLLAMA_NO_CLOUD=1`;
   4. `ollama pull qwen2.5-coder:7b`; record `ollama --version` and the model digest;
   5. run the full test suite (`pytest`); stop if anything fails;
   6. run `python experiment.py run --seeds …` (stage 1) or `python experiment.py revise --seeds …` (stage 2);
   7. write `experiment/results.json`;
   8. commit `experiment/work/` and `results.json` to a branch `experiment/run-<run number>` and upload the same files as a workflow artifact.
3. Start: GitHub → *Actions* → *experiment* → *Run workflow*, choose `stage`, `seeds` and optionally `tasks`.
4. Cost: on a private repository the run counts against the account's Actions minutes; on a public repository it is free.

## Procedure

1. **Dry run.** Stage 1 with one task and one seed, to measure the time per model call on the runner. The full run is only started after this estimate has been checked.
2. **Stage 1.** All ten tasks, seeds 1 to 5. Output: `experiment/work/s<seed>/reviews/`, `runs.jsonl`.
3. **Review.** Claude reads `experiment/work/s1/reviews/*.json` on the result branch and writes `experiment/work/s1/verdicts/*.json`, committed to the same branch.
4. **Stage 2.** The workflow runs on that branch with `stage = revise`, applies the verdicts, and scores the new code against the hidden tests. Steps 3 and 4 repeat at most once more.
5. **Results.** `python experiment.py results` writes `experiment/results.json`. The README and the project page take every number from that file.

## Run log

All times UTC. Every run was started by hand (`workflow_dispatch`) after an explicit go from the project owner for exactly that run, or for runs listed individually beforehand. Each run's versions are in `experiment/work/versions-<run>.txt` on its result branch.

| Run | Started | Duration | Workflow from | Commit | Stage | Seeds | Tasks | Outcome | Result branch | Counts |
|---|---|---|---|---|---|---|---|---|---|---|
| [1](https://github.com/EmilOhligs/local-ai/actions/runs/48142645532) | 2026-12-08 19:29 | 3 min | `main` | `cb1047f` | machine | 1 | E01 | success | `experiment/run-1` | pilot (dry run) |
| [2](https://github.com/EmilOhligs/local-ai/actions/runs/48152985983) | 2026-12-08 20:22 | 137 min | `experiment/run-1` | `73246bd` | machine | 1 2 3 | all | success | `experiment/run-2` | pilot, invalid (deviation 1) |
| [3](https://github.com/EmilOhligs/local-ai/actions/runs/48181849470) | 2026-12-08 22:57 | 65 min | `main` | `293a8f1` | machine | 1 2 3 | all | success | `experiment/run-3` | stage 1 |
| [4](https://github.com/EmilOhligs/local-ai/actions/runs/48199467904) | 2026-12-09 00:49 | 46 min | `experiment/run-3` | `064853b` | machine | 4 5 | all | success | `experiment/run-4` | stage 1 |
| [5](https://github.com/EmilOhligs/local-ai/actions/runs/48280107905) | 2026-12-09 10:20 | 15 min | `experiment/run-4` | `304040a` | revise | 1 | — | success | `experiment/run-5` | stage 2, seed 1, round 1 |
| [6](https://github.com/EmilOhligs/local-ai/actions/runs/48401520222) | 2026-12-09 20:46 | 12 min | `experiment/run-5` | `7b28ace` | revise | 1 | — | success | `experiment/run-6` | stage 2, seed 1, round 2 |
| [7](https://github.com/EmilOhligs/local-ai/actions/runs/48491868772) | 2026-12-10 06:59 | 50 min | `experiment/run-6` | `df8bce1` | revise | 2 3 4 5 | — | success | `experiment/run-7` | stage 2, seeds 2–5, round 1 |
| [8](https://github.com/EmilOhligs/local-ai/actions/runs/48556333653) | 2026-12-10 13:26 | 16 min | `experiment/run-7` | `eb7bec4` | revise | 2 3 4 5 | — | success | `experiment/run-8` | stage 2, seeds 2–5, round 2 |

Common to runs 1 to 8: runner image `ubuntu24 20261129.29.1`, Python 3.12.16, Ollama 0.40.21, bubblewrap 0.9.0, `ollama==0.6.5`, `pytest==9.2.0`, `ruff==0.17.6`, model `qwen2.5-coder:7b` with blob `sha256-60e05f2100071479f596b964f89f510f057ce397ea22f2833a0cfe029bfc2463`.

Reviewer verdicts are committed between the runs on the result branches, one commit per seed and round, each naming the reviewing model (Claude Opus 5.5) in its message. Round 1: 31 REVISE and 19 ACCEPT over five seeds. Round 2: 8 REVISE, 20 ACCEPT and 3 REPLAN. The data from runs 3 to 8 are merged into `main` from `experiment/run-8`.

Dry-run checks (run 1): bwrap started; versions and model digest recorded; test suite 114 passed, 1 skipped. The skipped test is `test_without_sandbox_is_red_and_runs_nothing`, which by design only runs where no sandbox is available; all sandbox escape tests ran under bwrap and passed. (The operating note before the run asked for "0 skipped"; that criterion was wrong for this one test.)

## Results

All numbers from `experiment/results.json` (10 tasks, seeds 1 to 5). Primary metric: share of tasks whose final code passes the hidden tests.

| Condition | Per seed (1, 2, 3, 4, 5) | Mean | SD |
|---|---|---|---|
| (a) single attempt | 0.6, 0.4, 0.4, 0.5, 0.4 | 0.46 | 0.089 |
| (b) machine feedback | 0.6, 0.5, 0.4, 0.5, 0.4 | 0.48 | 0.084 |
| (c) with reviewer | 0.9, 0.9, 1.0, 0.9, 0.9 | 0.92 | 0.045 |

Secondary: in (b) 0.62 of the tasks pass the visible tests; mean attempts in stage 1: 1.78; median model time per attempt: 71.7 s.

Per task, share of seeds passing the hidden tests:

| Task | (a) | (b) | (c) |
|---|---|---|---|
| E01 | 0.4 | 0.4 | 1.0 |
| E02 | 0.0 | 0.0 | 0.2 |
| E03 | 0.0 | 0.0 | 1.0 |
| E04 | 1.0 | 1.0 | 1.0 |
| E05 | 0.0 | 0.2 | 1.0 |
| E06 | 1.0 | 1.0 | 1.0 |
| E07 | 0.8 | 0.8 | 1.0 |
| E08 | 1.0 | 1.0 | 1.0 |
| E09 | 0.4 | 0.4 | 1.0 |
| E10 | 0.0 | 0.0 | 1.0 |

### What the results show

- Machine feedback barely helps: (b) is 2 points above (a). The model rarely fixes a failing test from the error message alone.
- Visible tests overstate correctness: 62 % pass them in (b), 48 % pass the hidden tests.
- With the reviewer, nine or ten of ten tasks pass in every seed. E02 (ISIN check) stays the exception: it passed in one seed; in three seeds the reviewer ended with REPLAN.

### What they do not show

- The reviewer's feedback often spelled out most of the fix, for example a complete regular expression for E03. `CLAUDE.md` asks for concrete feedback, so this is by design, but it means (c) measures how well the small model carries out a larger model's fix, not how well it finds one.
- The reviewer and the hidden tests can disagree. In round 2, the reviewer sessions of all five seeds independently found the same gap in E01: `str.upper()` turns `ſ` into `S`, so a non-ASCII letter passes as ASCII (`GB82WEſT12345698765432`; seed 5 used a lowercase variant). In seeds 4 and 5 the model fixed it. In seeds 1, 2 and 3 the final code still accepts the input and ends red on the visible tests plus the reviewer's tests, but passes the hidden tests, which do not cover the case, and so counts as correct. The reference solution has the same gap. The hidden tests were not changed after the run.
- The code from the last revision was not reviewed again. The eight tasks sent back in round 2 were scored by the hidden tests only.
- Ten small tasks, one model, one temperature; nothing here generalises to larger work.

## Deviations

### 1. ruff rules named explicitly (2026-12-08, after the pilot runs)

- **What happened.** Runs 1 and 2 (stage 1, seeds 1 to 3, branch `experiment/run-2`) used `ruff check --isolated` without a rule selection. ruff 0.17.6 includes import sorting (`I001`) in its default rules; earlier versions, on which the check was designed, did not. 27 of 30 task/seed combinations ended red, 24 of them on `I001` alone, often with code that was otherwise plausible. The model did not fix the import formatting after three rounds of feedback.
- **Change.** The check now passes `--select E4,E7,E9,F` (ruff's former defaults: syntax errors, undefined names, unused imports and variables) and so tests errors, not style, independent of the ruff version. Test: `tests/test_ruff_rules.py`. Tasks, hidden tests, prompts, model and settings are unchanged.
- **Consequence.** Runs 1 and 2 count as a pilot and are not part of the results. Stage 1 is run again in full from `main`. The pilot data stay on branch `experiment/run-2`.
- **Side observation (not a result).** Under the stricter rules the 7B model could not act on a pure formatting error message within three attempts.

### 2. New public repository with a single commit (2026-12-08, before run 1)

- The code was developed in a private repository whose history contained a private e-mail address. Before publication the identical file tree (`git ls-tree` compared, 72 files) was committed as a single commit `cb1047f` to a new public repository; the private repository was renamed and kept private.
- Consequence for the experiment: none for the code. Public repositories run on GitHub's larger standard runner (4 vCPUs, 16 GB RAM). All counted runs (3 to 8) ran in the public repository, so model times are comparable between them, but not with the original laptop measurement.

### 3. Stage 1 split into two runs (2026-12-08)

- Planned as one stage; run as run 3 (seeds 1 to 3, from `main`) and run 4 (seeds 4 and 5, from `experiment/run-3`) to stay well below the 360-minute job limit. Run 4 started from run 3's result branch, kept its 30 records unchanged and added 20; `experiment/work/runs.jsonl` on `experiment/run-4` holds all 50 stage-1 records.

### 4. Reviewer set-up for condition (c) (2026-12-09)

- The hidden tests were written in the same project as the reviewer instructions, by a Claude session. To keep the review blind, the verdicts for each seed and round are written by a fresh Claude session that is told not to open `experiment/hidden/`, `experiment/reference/`, `hidden_workspace/`, `results.json` or `runs.jsonl`, nor the project notes that contain the hidden tests.
- Known leak: the fresh session was automatically shown a short project note that contained the aggregate stage-1 results (conditions a and b, and the share passing the visible tests) but no test content. This could make the reviewer more sceptical of code that passes the visible tests. It is recorded here rather than corrected, because the note was shown before the reviewer started. It concerns the reviewer sessions for seed 1; the note was cleaned before the sessions for seeds 2 to 5 started.

### 5. Condition (c) extended to all five seeds (2026-12-09)

- Pre-registered: (c) on seed 1 only. After seed 1 was complete, the project owner decided to run (c) on seeds 2 to 5 as well, with the same procedure: a fresh, blind reviewer session per seed and round, at most two rounds, one revise run per round. (c) therefore has a mean and standard deviation over five seeds like (a) and (b).

## Limitations (known before the run)

- Ten small single-function tasks. The results say nothing about larger, multi-file work.
- One model at one temperature.
- Condition (c) on one seed only. (Extended to all five seeds, see Deviation 5.)
- The reviewer is a model as well; its verdicts can be wrong. All verdicts are kept in the repository so they can be checked.
- Run times are from a CPU runner.
