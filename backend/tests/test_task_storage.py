import json
from pathlib import Path

from services.task_storage import TaskStorage


def test_task_storage_init_creates_base_dir(tmp_path: Path):
    base_dir = tmp_path / "tasks"

    TaskStorage(base_dir=base_dir)

    assert base_dir.is_dir()


def test_create_task_dir_initializes_required_folders_and_manifest(tmp_path: Path):
    storage = TaskStorage(base_dir=tmp_path / "tasks")

    task_dir = storage.create_task_dir("task-123")

    assert task_dir == tmp_path / "tasks" / "task-123"
    assert task_dir.is_dir()
    assert (task_dir / "sources").is_dir()
    assert (task_dir / "synthesis").is_dir()
    assert (task_dir / "research").is_dir()
    assert (task_dir / "outputs").is_dir()
    assert (task_dir / "task.json").is_file()


def test_write_then_read_manifest_preserves_task_fields(tmp_path: Path):
    storage = TaskStorage(base_dir=tmp_path / "tasks")
    storage.create_task_dir("task-456")

    payload = {
        "task_id": "task-456",
        "status": "pending",
        "query": "调研虚拟实验室",
    }

    storage.write_manifest("task-456", payload)

    manifest_path = tmp_path / "tasks" / "task-456" / "task.json"
    persisted = json.loads(manifest_path.read_text(encoding="utf-8"))

    assert persisted == payload
    assert manifest_path.read_text(encoding="utf-8").startswith("{\n")
    assert "\\u" not in manifest_path.read_text(encoding="utf-8")
    assert storage.read_manifest("task-456") == payload
