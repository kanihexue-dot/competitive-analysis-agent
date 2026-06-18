from __future__ import annotations

from pathlib import Path

from services.task_storage import TaskStorage


class ReportGenerator:
    OUTPUT_FILES = ("research-draft.md", "final-report.md")
    REQUIRED_ARTIFACTS = (
        ("synthesis", "requirements-summary.md"),
        ("synthesis", "open-questions.md"),
        ("research", "product-analysis.md"),
        ("research", "technical-feasibility.md"),
    )

    def __init__(self, storage: TaskStorage):
        self.storage = storage

    def generate(self, task_id: str) -> None:
        task_dir = self.storage.create_task_dir(task_id)
        self._ensure_required_artifacts(task_dir)
        outputs_dir = task_dir / "outputs"
        self._reset_outputs(outputs_dir)

        draft = self._build_research_draft(task_id, task_dir)
        final_report = self._build_final_report(task_id, task_dir)

        (outputs_dir / "research-draft.md").write_text(draft, encoding="utf-8")
        (outputs_dir / "final-report.md").write_text(final_report, encoding="utf-8")

        manifest = self.storage.read_manifest(task_id)
        manifest["status"] = "report_ready"
        self.storage.write_manifest(task_id, manifest)

    def _build_research_draft(self, task_id: str, task_dir: Path) -> str:
        synthesis_sections = self._read_sections(task_dir / "synthesis")
        research_sections = self._read_sections(task_dir / "research")

        synthesis_body = self._join_sections(synthesis_sections)
        research_body = self._join_sections(research_sections)

        return (
            f"# Research Draft\n\n"
            f"Task ID: {task_id}\n\n"
            "## Synthesis Artifacts\n\n"
            f"{synthesis_body}\n\n"
            "## Research Artifacts\n\n"
            f"{research_body}\n"
        )

    def _build_final_report(self, task_id: str, task_dir: Path) -> str:
        requirements = self._read_text(task_dir / "synthesis" / "requirements-summary.md")
        open_questions = self._read_text(task_dir / "synthesis" / "open-questions.md")
        product_analysis = self._read_text(task_dir / "research" / "product-analysis.md")
        technical_feasibility = self._read_text(task_dir / "research" / "technical-feasibility.md")
        product_signals = self._content_lines(product_analysis)
        technical_signals = self._content_lines(technical_feasibility)

        return (
            "# Final Report\n\n"
            "## Boss Summary\n\n"
            f"- Task: {task_id}\n"
            f"- Grounding from requirements: {self._first_content_line(requirements)}\n"
            f"- Product signal: {product_signals[0] if product_signals else 'Not available.'}\n"
            f"- Technical fit: {technical_signals[0] if technical_signals else 'Not available.'}\n"
            f"- Decision pressure: {self._first_content_line(open_questions)}\n"
        )

    def _ensure_required_artifacts(self, task_dir: Path) -> None:
        missing = [
            f"{directory}/{file_name}"
            for directory, file_name in self.REQUIRED_ARTIFACTS
            if not (task_dir / directory / file_name).is_file()
        ]
        if missing:
            raise ValueError(
                "Required report artifacts are missing. "
                + ", ".join(missing)
            )

    def _reset_outputs(self, outputs_dir: Path) -> None:
        for path in outputs_dir.iterdir():
            if path.is_file() and path.name not in self.OUTPUT_FILES:
                path.unlink()

    def _read_sections(self, directory: Path) -> list[tuple[str, str]]:
        return [
            (path.name, path.read_text(encoding="utf-8").strip())
            for path in sorted(directory.iterdir())
            if path.is_file()
        ]

    def _join_sections(self, sections: list[tuple[str, str]]) -> str:
        if not sections:
            return "_No artifacts found._"

        return "\n\n".join(
            f"### {name}\n\n{body}" for name, body in sections
        )

    def _read_text(self, path: Path) -> str:
        if not path.is_file():
            return ""
        return path.read_text(encoding="utf-8")

    def _first_content_line(self, text: str) -> str:
        content_lines = self._content_lines(text)
        if content_lines:
            return content_lines[0]
        return "Not available."

    def _content_lines(self, text: str) -> list[str]:
        lines: list[str] = []
        for line in text.splitlines():
            stripped = line.strip()
            if stripped and not stripped.startswith("#"):
                lines.append(stripped.removeprefix("- ").strip())
        return lines
