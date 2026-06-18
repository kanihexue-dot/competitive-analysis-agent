from pathlib import Path

import pytest

from services.report_generator import ReportGenerator
from services.task_storage import TaskStorage


def test_generate_writes_required_outputs_with_research_content(tmp_path: Path):
    storage = TaskStorage(base_dir=tmp_path / "tasks")
    task_dir = storage.create_task_dir("task-123")
    _seed_artifacts(task_dir)
    (task_dir / "outputs" / "stale-output.md").write_text("stale", encoding="utf-8")

    generator = ReportGenerator(storage=storage)

    generator.generate("task-123")

    outputs_dir = task_dir / "outputs"

    assert sorted(path.name for path in outputs_dir.iterdir()) == [
        "final-report.md",
        "research-draft.md",
    ]

    draft = (outputs_dir / "research-draft.md").read_text(encoding="utf-8")
    final_report = (outputs_dir / "final-report.md").read_text(encoding="utf-8")

    assert "# Research Draft" in draft
    assert "product-analysis.md" in draft
    assert "technical-feasibility.md" in draft
    assert "Students need immediate mistake feedback during circuit assembly." in draft
    assert "A single class period pilot is realistic with one guided experiment." in draft

    assert "# Final Report" in final_report
    assert "Boss Summary" in final_report
    assert "Immediate feedback reduces abandonment during setup." in final_report
    assert "single class period pilot is realistic" in final_report


def test_generate_updates_manifest_status_to_report_ready(tmp_path: Path):
    storage = TaskStorage(base_dir=tmp_path / "tasks")
    task_dir = storage.create_task_dir("task-456")
    _seed_artifacts(task_dir)

    generator = ReportGenerator(storage=storage)

    generator.generate("task-456")

    assert storage.read_manifest("task-456") == {
        "task_id": "task-456",
        "status": "report_ready",
    }


def test_generate_requires_mvp_artifacts_before_writing_outputs_or_status(tmp_path: Path):
    storage = TaskStorage(base_dir=tmp_path / "tasks")
    task_dir = storage.create_task_dir("task-789")
    (task_dir / "synthesis" / "requirements-summary.md").write_text(
        "# Requirements Summary\n\n- Audience: middle school teachers\n",
        encoding="utf-8",
    )
    (task_dir / "outputs" / "stale-output.md").write_text("stale", encoding="utf-8")

    generator = ReportGenerator(storage=storage)

    with pytest.raises(ValueError, match="Required report artifacts are missing."):
        generator.generate("task-789")

    assert sorted(path.name for path in (task_dir / "outputs").iterdir()) == [
        "stale-output.md",
    ]
    assert storage.read_manifest("task-789") == {
        "task_id": "task-789",
        "status": "pending",
    }


def _seed_artifacts(task_dir: Path) -> None:
    (task_dir / "synthesis" / "requirements-summary.md").write_text(
        "# Requirements Summary\n\n"
        "- Audience: middle school teachers\n"
        "- Goal: validate one lab loop\n",
        encoding="utf-8",
    )
    (task_dir / "synthesis" / "open-questions.md").write_text(
        "# Open Questions\n\n"
        "- Which experiment should launch first?\n",
        encoding="utf-8",
    )
    (task_dir / "synthesis" / "research-plan.md").write_text(
        "# Research Plan\n\n"
        "1. Validate one high-frequency classroom scenario.\n"
        "2. Confirm the minimum feedback needed for students.\n",
        encoding="utf-8",
    )
    (task_dir / "research" / "product-analysis.md").write_text(
        "# Product Analysis\n\n"
        "- Immediate feedback reduces abandonment during setup.\n"
        "- Students need immediate mistake feedback during circuit assembly.\n",
        encoding="utf-8",
    )
    (task_dir / "research" / "technical-feasibility.md").write_text(
        "# Technical Feasibility\n\n"
        "- A single class period pilot is realistic with one guided experiment.\n"
        "- A 2D rules-based interaction model is sufficient for the MVP.\n",
        encoding="utf-8",
    )
