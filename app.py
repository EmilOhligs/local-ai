"""Streamlit entry point with navigation."""

import streamlit as st

st.set_page_config(page_title="local-ai")
st.navigation(
    [
        st.Page("pages/chat.py", title="Chat", default=True),
        st.Page("pages/tasks.py", title="Tasks"),
        st.Page("pages/review.py", title="Review"),
    ]
).run()
