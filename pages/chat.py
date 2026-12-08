"""Chat page with the local Ollama model."""

import ollama
import streamlit as st

from runner import MODEL, ROOT

st.title("local-ai – Chat")

try:
    models = [m.model for m in ollama.list().models if not m.model.endswith("cloud")]
except (ConnectionError, ollama.ResponseError):
    st.error(
        "Ollama is not reachable. Start it with: OLLAMA_NO_CLOUD=1 ollama serve"
    )
    st.stop()

presets = [p.stem for p in sorted((ROOT / "prompts").glob("*.txt"))]
model = st.sidebar.selectbox(
    "Model", models, index=models.index(MODEL) if MODEL in models else 0, key="model"
)
preset = st.sidebar.selectbox(
    "Preset", presets, index=presets.index("general"), key="preset"
)
files = st.sidebar.file_uploader("Files as context", accept_multiple_files=True)

messages = st.session_state.setdefault("messages", [])
for m in messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

if text := st.chat_input("Message"):
    for f in files:
        text += (
            f"\n\n# File {f.name}\n{f.getvalue().decode('utf-8', errors='replace')}"
        )
    messages.append({"role": "user", "content": text})
    with st.chat_message("user"):
        st.markdown(text)
    system = (ROOT / "prompts" / f"{preset}.txt").read_text()
    stream = ollama.chat(
        model=model,
        messages=[{"role": "system", "content": system}] + messages,
        stream=True,
        options={"num_ctx": 8192},
    )
    with st.chat_message("assistant"):
        answer = st.write_stream(chunk["message"]["content"] for chunk in stream)
    messages.append({"role": "assistant", "content": answer})
