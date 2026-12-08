"""Tasks page: status, log and code, start runs."""

import json

import streamlit as st

import runner


def start(ids, base):
    for task_id in ids:
        try:
            with st.spinner(f"{task_id} is running …"):
                runner.run_task(task_id, base=base)
        except Exception as error:  # noqa: BLE001 - any run error is only shown
            st.error(f"{task_id}: {error}")


base = runner.ROOT
st.title("Tasks")
ids = [p.stem for p in sorted((base / "tasks").glob("T*.json"))]
rows = [
    {
        "Task": i,
        "Goal": json.loads((base / "tasks" / f"{i}.json").read_text())["goal"],
        "Status": runner.status(i, base=base),
    }
    for i in ids
]

st.button(
    "Start all open",
    key="start_all",
    on_click=start,
    args=([r["Task"] for r in rows if r["Status"] == "open"], base),
)
st.dataframe(rows, hide_index=True)
for row in rows:
    i, status = row["Task"], row["Status"]
    with st.expander(f"{i} – {status}"):
        st.button(
            "Start",
            key=f"start_{i}",
            disabled=status == "running",
            on_click=start,
            args=([i], base),
        )
        log = base / "runs" / f"{i}.log"
        if log.exists():
            st.caption("Log")
            st.code(log.read_text(), language=None)
        review = base / "reviews" / f"{i}.json"
        if review.exists() and (code := json.loads(review.read_text())["code"]):
            st.caption("Code")
            st.code(code, language="python")
