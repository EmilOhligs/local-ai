import json
from pathlib import Path

TASKS = Path(__file__).parent.parent / "tasks"
FIELDS = {
    "id": str,
    "goal": str,
    "target_file": str,
    "signature": str,
    "requirements": list,
    "context": str,
    "tests_file": str,
    "tests": str,
}


def test_example_task_exists():
    assert (TASKS / "T00.json").is_file()


def test_tasks_have_all_fields():
    for path in TASKS.glob("T*.json"):
        task = json.loads(path.read_text())
        for field, kind in FIELDS.items():
            assert isinstance(task.get(field), kind), f"{path.name}: {field}"
        assert task["id"] == path.stem
        assert task["requirements"], f"{path.name}: requirements leer"
