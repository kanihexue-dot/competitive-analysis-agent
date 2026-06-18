import json
from pathlib import Path

import pytest

from services.source_importer import SourceImporter
from services.source_synthesizer import SourceSynthesizer
from services.task_storage import TaskStorage


def test_summarize_writes_expected_synthesis_artifacts(tmp_path: Path):
    storage = TaskStorage(base_dir=tmp_path / "tasks")
    importer = SourceImporter(storage=storage)
    synthesizer = SourceSynthesizer(storage=storage)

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

    synthesizer.summarize("task-123")

    synthesis_dir = tmp_path / "tasks" / "task-123" / "synthesis"
    evidence_map = json.loads((synthesis_dir / "evidence-map.json").read_text(encoding="utf-8"))

    assert evidence_map == {
        "task_id": "task-123",
        "sources": [
            {"name": "deep-research.md", "kind": "markdown"},
            {"name": "faq.md", "kind": "markdown"},
            {"name": "links.json", "kind": "json"},
            {"name": "meeting-notes.md", "kind": "markdown"},
            {"name": "research-questions.md", "kind": "markdown"},
        ],
    }
    assert (synthesis_dir / "requirements-summary.md").read_text(encoding="utf-8") == (
        "# Requirements Summary\n\n"
        "- Sources reviewed: 5\n"
        "- Ready for confirmation: yes\n"
    )
    assert (synthesis_dir / "open-questions.md").read_text(encoding="utf-8") == (
        "# Open Questions\n\n"
        "- What user jobs should the MVP support?\n"
        "- Which competitors matter most?\n"
    )
    assert (synthesis_dir / "research-plan.md").read_text(encoding="utf-8") == (
        "# Research Plan\n\n"
        "1. Confirm scope with the imported sources.\n"
        "2. Resolve the open questions.\n"
        "3. Approve the next research pass.\n"
    )


def test_summarize_updates_manifest_status_to_needs_confirmation(tmp_path: Path):
    storage = TaskStorage(base_dir=tmp_path / "tasks")
    importer = SourceImporter(storage=storage)
    synthesizer = SourceSynthesizer(storage=storage)

    importer.import_package(
        task_id="task-456",
        meeting_notes="notes",
        faq="faq",
        deep_research="research",
        links=["https://example.com"],
        research_questions=["What should we learn?"],
    )

    synthesizer.summarize("task-456")

    assert storage.read_manifest("task-456") == {
        "task_id": "task-456",
        "status": "needs_confirmation",
    }


def test_summarize_requires_imported_source_package(tmp_path: Path):
    storage = TaskStorage(base_dir=tmp_path / "tasks")
    storage.create_task_dir("task-empty")
    synthesizer = SourceSynthesizer(storage=storage)

    with pytest.raises(ValueError, match="Imported sources are required before synthesis."):
        synthesizer.summarize("task-empty")

    synthesis_dir = tmp_path / "tasks" / "task-empty" / "synthesis"

    assert list(synthesis_dir.iterdir()) == []
    assert storage.read_manifest("task-empty") == {
        "task_id": "task-empty",
        "status": "pending",
    }
