from __future__ import annotations

import json

from services.task_storage import TaskStorage


class SourceSynthesizer:
    REQUIRED_SOURCE_FILES = (
        "meeting-notes.md",
        "faq.md",
        "deep-research.md",
        "links.json",
        "research-questions.md",
    )

    def __init__(self, storage: TaskStorage):
        self.storage = storage

    def summarize(self, task_id: str) -> None:
        task_dir = self.storage.create_task_dir(task_id)
        sources_dir = task_dir / "sources"
        synthesis_dir = task_dir / "synthesis"
        self._ensure_imported_sources(sources_dir)

        source_files = sorted(path for path in sources_dir.iterdir() if path.is_file())
        evidence_map = {
            "task_id": task_id,
            "sources": [
                {
                    "name": path.name,
                    "kind": "json" if path.suffix == ".json" else "markdown",
                }
                for path in source_files
            ],
        }
        (synthesis_dir / "evidence-map.json").write_text(
            json.dumps(evidence_map, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        (synthesis_dir / "requirements-summary.md").write_text(
            "# Requirements Summary\n\n"
            f"- Sources reviewed: {len(source_files)}\n"
            "- Ready for confirmation: yes\n",
            encoding="utf-8",
        )

        imported_questions = self._read_questions(sources_dir / "research-questions.md")
        questions_body = "".join(f"- {question}\n" for question in imported_questions) or "- None yet.\n"
        (synthesis_dir / "open-questions.md").write_text(
            "# Open Questions\n\n" + questions_body,
            encoding="utf-8",
        )

        (synthesis_dir / "research-plan.md").write_text(
            "# Research Plan\n\n"
            "1. Confirm scope with the imported sources.\n"
            "2. Resolve the open questions.\n"
            "3. Approve the next research pass.\n",
            encoding="utf-8",
        )

        manifest = self.storage.read_manifest(task_id)
        manifest["status"] = "needs_confirmation"
        self.storage.write_manifest(task_id, manifest)

    def _ensure_imported_sources(self, sources_dir) -> None:
        missing_files = [
            file_name for file_name in self.REQUIRED_SOURCE_FILES if not (sources_dir / file_name).is_file()
        ]
        if missing_files:
            raise ValueError("Imported sources are required before synthesis.")

    def _read_questions(self, path) -> list[str]:
        if not path.exists():
            return []

        return [
            line.removeprefix("- ").strip()
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
