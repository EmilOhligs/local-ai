"""Review page: decide open reviews, view and apply verdicts."""

import json
from pathlib import Path

import streamlit as st

import runner


def decide(task_id, kind, base):
    issues = [] if kind == "ACCEPT" else ["Rejected by hand"]
    verdict = {
        "task_id": task_id,
        "verdict": kind,
        "issues": issues,
        "feedback_for_coder": "",
        "new_tests": "",
    }
    path = base / "verdicts" / f"{task_id}.json"
    path.write_text(json.dumps(verdict, indent=2, ensure_ascii=False))


def revise(task_id, base):
    try:
        with st.spinner(f"Revising {task_id} …"):
            runner.apply_verdict(task_id, base=base)
    except Exception as error:  # noqa: BLE001 - any revision error is only shown
        st.error(f"{task_id}: {error}")


base = runner.ROOT
review_md = (
    Path(__file__).resolve().parent.parent / "prompts" / "review.md"
).read_text()
st.title("Review")
ids = [p.stem for p in sorted((base / "tasks").glob("T*.json"))]

st.subheader("Open reviews")
open_ids = [i for i in ids if runner.status(i, base=base) == "in review"]
for i in open_ids:
    review = json.loads((base / "reviews" / f"{i}.json").read_text())
    with st.expander(
        f"{i} – {review['machine_result']} after {review['attempts']} attempt(s)"
    ):
        if review["last_error"]:
            st.caption("Last error")
            st.code(review["last_error"], language=None)
        if review["code"]:
            st.caption("Code")
            st.code(review["code"], language="python")
        prompt = (
            review_md
            + "\n```json\n"
            + json.dumps(review, indent=2, ensure_ascii=False)
            + "\n```"
        )
        st.caption("Review prompt (copy icon at the top right)")
        st.code(prompt, language=None)
        st.button(
            "Accept", key=f"accept_{i}", on_click=decide, args=(i, "ACCEPT", base)
        )
        st.button(
            "Reject", key=f"reject_{i}", on_click=decide, args=(i, "REPLAN", base)
        )
if not open_ids:
    st.info("No open reviews.")

st.subheader("Verdicts")
for i in ids:
    path = base / "verdicts" / f"{i}.json"
    if not path.exists():
        continue
    verdict = json.loads(path.read_text())
    st.markdown(f"**{i}**: {verdict['verdict']}")
    if verdict["issues"]:
        st.markdown("\n".join(f"- {issue}" for issue in verdict["issues"]))
    if verdict["verdict"] == "REVISE":
        st.button(
            "Start revision", key=f"revise_{i}", on_click=revise, args=(i, base)
        )
