import json
from pathlib import Path


class TaskStorage:
    REQUIRED_DIRS = ("sources", "synthesis", "research", "outputs")

    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def _task_dir(self, task_id: str) -> Path:
        return self.base_dir / task_id

    def _manifest_path(self, task_id: str) -> Path:
        return self._task_dir(task_id) / "task.json"

    def create_task_dir(self, task_id: str) -> Path:
        task_dir = self._task_dir(task_id)
        task_dir.mkdir(parents=True, exist_ok=True)

        for directory_name in self.REQUIRED_DIRS:
            (task_dir / directory_name).mkdir(exist_ok=True)

        manifest_path = self._manifest_path(task_id)
        if not manifest_path.exists():
            manifest_path.write_text(
                json.dumps({"task_id": task_id, "status": "pending"}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )

        return task_dir

    def write_manifest(self, task_id: str, payload: dict) -> None:
        self.create_task_dir(task_id)
        manifest_path = self._manifest_path(task_id)
        manifest_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def read_manifest(self, task_id: str) -> dict:
        self.create_task_dir(task_id)
        manifest_path = self._manifest_path(task_id)
        return json.loads(manifest_path.read_text(encoding="utf-8"))
