"""Publication checks for the public repository (draft).

Expected to fail until translation, licence, experiment and documentation
are done. Website and repository language is English.
"""

import json
import re
import subprocess

import pytest

import runner

ROOT = runner.ROOT
TEXT_SUFFIXES = {".py", ".md", ".txt", ".json", ".toml", ".yml", ".yaml", ".sb"}
GERMAN = re.compile(r"[äöüÄÖÜß]|\b(und|nicht|oder|wird|eine|einer|für|mit|ist)\b")


def tracked_files():
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True)
    return [ROOT / line for line in out.stdout.splitlines()]


def text_files():
    # experiment/work is raw run data: task copies, model code and verdicts with
    # synthetic test inputs (umlauts, example addresses) and runner paths.
    skip = {"experiment/reference", "experiment/hidden", "experiment/tasks", "experiment/work"}
    for path in tracked_files():
        rel = path.relative_to(ROOT).as_posix()
        if rel == "tests/test_publication.py":
            continue
        if path.suffix in TEXT_SUFFIXES and not any(rel.startswith(s) for s in skip):
            yield path, rel


def test_license_is_mit():
    text = (ROOT / "LICENSE").read_text()
    assert "MIT License" in text


def test_no_german_text():
    hits = []
    for path, rel in text_files():
        for number, line in enumerate(path.read_text().splitlines(), 1):
            if GERMAN.search(line):
                hits.append(f"{rel}:{number}: {line.strip()[:80]}")
    assert not hits, "German text left:\n" + "\n".join(hits[:30])


def test_no_private_contact_data_or_local_paths():
    # No backslash before the address: in JSON text "\n@pytest.mark" is not an e-mail address.
    pattern = re.compile(r"(?<![\\\w.+-])[\w.+-]+@(?!users\.noreply\.github\.com)[\w-]+\.[\w.]+|/Users/\w+|/home/\w+")
    hits = []
    for path, rel in text_files():
        for number, line in enumerate(path.read_text().splitlines(), 1):
            if pattern.search(line) and "example.com" not in line:
                hits.append(f"{rel}:{number}")
    assert not hits, hits


def test_history_has_no_private_email():
    out = subprocess.run(["git", "log", "--format=%ae %ce"], cwd=ROOT, capture_output=True, text=True, check=True)
    emails = set(out.stdout.split())
    allowed = {"noreply@github.com", "noreply@anthropic.com"}
    assert all(e.endswith("@users.noreply.github.com") or e in allowed for e in emails), emails


def test_run_data_has_no_personal_mailbox_or_mac_path():
    pattern = re.compile(r"@(gmail|googlemail|gmx|web|icloud|outlook|hotmail|yahoo)\.|/Users/\w+", re.IGNORECASE)
    hits = []
    for path in tracked_files():
        rel = path.relative_to(ROOT).as_posix()
        if rel.startswith("experiment/work/") and path.suffix in TEXT_SUFFIXES:
            hits += [f"{rel}:{n}" for n, line in enumerate(path.read_text().splitlines(), 1) if pattern.search(line)]
    assert not hits, hits


@pytest.mark.parametrize("name", ["README.md", "EXPERIMENT.md", "PRIOR_WORK.md"])
def test_documents_exist(name):
    assert (ROOT / name).exists()


def test_readme_sections():
    text = (ROOT / "README.md").read_text()
    for heading in ("## How it works", "## Results", "## Limitations", "## Quick start", "## License"):
        assert heading in text


def test_prior_work_is_dated_and_has_3_to_5_entries():
    text = (ROOT / "PRIOR_WORK.md").read_text()
    assert re.search(r"20\d\d-\d\d-\d\d", text)
    entries = re.findall(r"^- .+(arXiv|doi\.org|https?://)", text, re.MULTILINE)
    assert 3 <= len(entries) <= 5


def test_results_json_has_spread_over_five_seeds():
    res = json.loads((ROOT / "experiment" / "results.json").read_text())
    for name in ("a_single_attempt", "b_machine_feedback", "c_with_reviewer"):
        cond = res["conditions"][name]
        assert "mean" in cond
    b = res["conditions"]["b_machine_feedback"]
    assert len(b["seeds"]) >= 5 and b["std"] is not None
    assert res["n_tasks"] == 10


def test_readme_numbers_come_from_results_json():
    res = json.loads((ROOT / "experiment" / "results.json").read_text())
    readme = (ROOT / "README.md").read_text()
    for name in ("a_single_attempt", "b_machine_feedback"):
        cond = res["conditions"][name]
        assert f"{cond['mean'] * 100:.1f} %" in readme or f"{cond['mean'] * 100:.1f}%" in readme, name
