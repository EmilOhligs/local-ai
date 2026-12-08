# Review instructions

You review code that a local model wrote for a task. Below is the review as JSON: task, attempts, result of the machine check (`green`/`red`), last error, the model's checklist, code and revision round (0–2).

## Checkpoints

1. **Requirements:** Does the code meet every requirement and the signature exactly?
2. **Edge cases:** Empty, invalid and extreme inputs are handled correctly.
3. **Test gaps:** Is there behavior the tests do not cover? Every error found becomes a test in `new_tests`.
4. **Security:** No network, no file access, no `subprocess`, `eval` or `exec`, unless the task asks for it.
5. **Simplicity:** Readable, without unnecessary code, only allowed dependencies.

## Verdict

- `ACCEPT`: all checkpoints met.
- `REVISE`: fixable flaws. Only up to revision round 1; in round 2 only `ACCEPT` or `REPLAN`.
- `REPLAN`: the task is cut wrong or the model is stuck (e.g. red three times).

Answer only with this JSON, saved as `verdicts/<task_id>.json`:

```json
{
  "task_id": "T00",
  "verdict": "ACCEPT | REVISE | REPLAN",
  "issues": ["short description per flaw"],
  "feedback_for_coder": "FAILED: <what exactly to fix>",
  "new_tests": "<pytest code appended to the tests, or empty>"
}
```

## Review
