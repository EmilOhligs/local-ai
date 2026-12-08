import ollama
import pytest
from streamlit.testing.v1 import AppTest

from runner import ROOT

Model = ollama.ListResponse.Model


@pytest.fixture
def chat_calls(monkeypatch):
    calls = []

    def fake_list():
        return ollama.ListResponse(
            models=[
                Model(model="llama3.2:3b"),
                Model(model="gpt-oss:20b-cloud"),
                Model(model="qwen2.5-coder:7b"),
            ]
        )

    def fake_chat(**kwargs):
        calls.append(kwargs)
        return iter([{"message": {"content": "Hel"}}, {"message": {"content": "lo!"}}])

    monkeypatch.setattr(ollama, "list", fake_list)
    monkeypatch.setattr(ollama, "chat", fake_chat)
    return calls


def app():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30)
    return at.run()


def prompt(name):
    return (ROOT / "prompts" / f"{name}.txt").read_text()


def test_only_local_models_with_coder_preselected(chat_calls):
    at = app()
    model = at.sidebar.selectbox(key="model")
    assert model.options == ["llama3.2:3b", "qwen2.5-coder:7b"]
    assert model.value == "qwen2.5-coder:7b"


def test_presets_from_prompt_files(chat_calls):
    at = app()
    preset = at.sidebar.selectbox(key="preset")
    assert set(preset.options) >= {"coder", "general"}
    assert preset.value == "general"


def test_chat_streams_answer_with_system_prompt(chat_calls):
    at = app()
    at.chat_input[0].set_value("Hello").run()

    [call] = chat_calls
    assert call["model"] == "qwen2.5-coder:7b"
    assert call["stream"] is True
    assert call["messages"] == [
        {"role": "system", "content": prompt("general")},
        {"role": "user", "content": "Hello"},
    ]
    assistant = at.chat_message[-1]
    assert assistant.name == "assistant"
    assert "Hello!" in assistant.markdown[0].value
    assert not at.exception


def test_history_and_changed_settings(chat_calls):
    at = app()
    at.chat_input[0].set_value("Hello").run()
    at.sidebar.selectbox(key="model").set_value("llama3.2:3b")
    at.sidebar.selectbox(key="preset").set_value("coder")
    at.chat_input[0].set_value("Go on").run()

    call = chat_calls[-1]
    assert call["model"] == "llama3.2:3b"
    assert call["messages"] == [
        {"role": "system", "content": prompt("coder")},
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hello!"},
        {"role": "user", "content": "Go on"},
    ]
    assert len(at.chat_message) == 4


def test_uploaded_file_goes_into_context(chat_calls):
    at = app()
    at.sidebar.file_uploader[0].set_value(
        ("note.txt", b"Content of the file", "text/plain")
    )
    at.run()
    at.chat_input[0].set_value("Summarize").run()

    user = chat_calls[0]["messages"][-1]["content"]
    assert user.startswith("Summarize")
    assert "note.txt" in user
    assert "Content of the file" in user


def test_error_when_ollama_is_not_running(monkeypatch):
    def broken_list():
        raise ConnectionError("connection refused")

    monkeypatch.setattr(ollama, "list", broken_list)
    at = app()
    assert "Ollama" in at.error[0].value
    assert not at.exception
