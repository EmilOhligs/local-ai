"""Specification tests for .github/workflows/experiment.yml (draft).

Text checks only, so no YAML library is needed. The workflow runs the
experiment on a GitHub-hosted Linux runner. It starts only by hand.
"""

import re

import pytest

import runner

WORKFLOW = runner.ROOT / ".github" / "workflows" / "experiment.yml"


@pytest.fixture(scope="module")
def text():
    return WORKFLOW.read_text()


def test_only_manual_start(text):
    assert "workflow_dispatch:" in text
    for trigger in ("push:", "pull_request:", "schedule:", "workflow_run:", "repository_dispatch:"):
        assert trigger not in text, f"{trigger} would start the run without Emil"


def test_inputs(text):
    for name in ("stage:", "seeds:", "tasks:"):
        assert name in text
    assert "machine" in text and "revise" in text


def test_pinned_ollama_and_model(text):
    assert re.search(r"OLLAMA_VERSION:\s*['\"]?\d+\.\d+\.\d+", text), "Ollama version must be pinned"
    assert f"ollama pull {runner.MODEL}" in text
    assert re.search(r"OLLAMA_NO_CLOUD:\s*['\"]?1", text)


def test_records_versions(text):
    assert "ollama --version" in text
    assert re.search(r"ollama (show|list)", text), "model digest must be recorded"


def test_sandbox_installed(text):
    assert "bubblewrap" in text


def test_suite_runs_before_experiment(text):
    assert text.index("pytest") < text.index("experiment.py")


def test_results_saved_to_branch_and_artifact(text):
    assert "upload-artifact" in text
    assert re.search(r"experiment/run-", text), "results go to a branch experiment/run-..."
    assert "git push" in text


def test_minimal_permissions_and_no_api_key(text):
    assert re.search(r"permissions:\s*\n\s*contents:\s*write", text)
    assert "ANTHROPIC_API_KEY" not in text
    secrets = set(re.findall(r"secrets\.([A-Z_]+)", text))
    assert secrets <= {"GITHUB_TOKEN"}


def test_time_limit(text):
    limits = [int(m) for m in re.findall(r"timeout-minutes:\s*(\d+)", text)]
    assert limits and max(limits) <= 360
