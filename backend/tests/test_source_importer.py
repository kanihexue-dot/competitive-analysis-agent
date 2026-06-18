import json
from pathlib import Path

from services.source_importer import SourceImporter
from services.task_storage import TaskStorage


def test_import_package_writes_expected_source_files(tmp_path: Path):
    storage = TaskStorage(base_dir=tmp_path / "tasks")
    storage.create_task_dir("task-123")
    importer = SourceImporter(storage=storage)

    importer.import_package(
        task_id="task-123",
        meeting_notes="# Meeting\n- note 1",
        faq="Q: What is it?\nA: A virtual lab.",
        deep_research="Long-form research content.",
        links=["https://example.com/a", "https://example.com/b"],
        research_questions=[
            "What user jobs should the MVP support?",
            "Which competitors matter most?",
        ],
    )

    sources_dir = tmp_path / "tasks" / "task-123" / "sources"

    assert (sources_dir / "meeting-notes.md").read_text(encoding="utf-8") == "# Meeting\n- note 1"
    assert (sources_dir / "faq.md").read_text(encoding="utf-8") == "Q: What is it?\nA: A virtual lab."
    assert (sources_dir / "deep-research.md").read_text(encoding="utf-8") == "Long-form research content."
    assert json.loads((sources_dir / "links.json").read_text(encoding="utf-8")) == [
        "https://example.com/a",
        "https://example.com/b",
    ]
    assert (sources_dir / "research-questions.md").read_text(encoding="utf-8") == (
        "- What user jobs should the MVP support?\n"
        "- Which competitors matter most?\n"
    )


def test_import_package_updates_manifest_status_to_sources_ready(tmp_path: Path):
    storage = TaskStorage(base_dir=tmp_path / "tasks")
    storage.write_manifest(
        "task-456",
        {
            "task_id": "task-456",
            "status": "draft",
            "query": "Light Decision Studio MVP",
        },
    )
    importer = SourceImporter(storage=storage)

    importer.import_package(
        task_id="task-456",
        meeting_notes="notes",
        faq="faq",
        deep_research="research",
        links=["https://example.com"],
        research_questions=["What should we learn?"],
    )

    assert storage.read_manifest("task-456") == {
        "task_id": "task-456",
        "status": "sources_ready",
        "query": "Light Decision Studio MVP",
    }
