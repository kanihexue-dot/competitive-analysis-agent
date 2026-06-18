from __future__ import annotations

import json
from pathlib import Path

from services.task_storage import TaskStorage


class SourceImporter:
    def __init__(self, storage: TaskStorage):
        self.storage = storage

    def import_package(
        self,
        *,
        task_id: str,
        meeting_notes: str,
        faq: str,
        deep_research: str,
        links: list[str],
        research_questions: list[str],
    ) -> None:
        task_dir = self.storage.create_task_dir(task_id)
        sources_dir = task_dir / "sources"

        self._write_text(sources_dir / "meeting-notes.md", meeting_notes)
        self._write_text(sources_dir / "faq.md", faq)
        self._write_text(sources_dir / "deep-research.md", deep_research)
        (sources_dir / "links.json").write_text(
            json.dumps(links, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        questions_body = "".join(f"- {question}\n" for question in research_questions)
        self._write_text(sources_dir / "research-questions.md", questions_body)

        manifest = self.storage.read_manifest(task_id)
        manifest["status"] = "sources_ready"
        self.storage.write_manifest(task_id, manifest)

    def _write_text(self, path: Path, content: str) -> None:
        path.write_text(content, encoding="utf-8")
