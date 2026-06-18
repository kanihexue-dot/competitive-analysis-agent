# Light Decision Studio MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the smallest end-to-end local workflow that imports one source package, pauses once for confirmation, then generates a structured research draft and a final report.

**Architecture:** Keep the workflow file-backed and local-first. Reuse the existing FastAPI backend, add only the minimum persistence and orchestration needed for one virtual-lab research task, and expose it through a thin UI with three screens: overview, confirmation, and report.

**Tech Stack:** FastAPI, Pydantic v2, pytest, local filesystem task directories, Next.js frontend, existing project API layer

---

## File Structure

### Files to Create

- `backend/services/task_storage.py`
  Minimal file-backed task storage for one task directory lifecycle.
- `backend/services/source_importer.py`
  Imports a source package into the task directory.
- `backend/services/source_synthesizer.py`
  Produces evidence map, requirements summary, open questions, and research plan.
- `backend/services/report_generator.py`
  Generates `research-draft.md` and `final-report.md` from saved artifacts.
- `backend/tests/test_task_storage.py`
  Storage tests.
- `backend/tests/test_source_importer.py`
  Source package import tests.
- `backend/tests/test_source_synthesizer.py`
  Source digestion tests.
- `backend/tests/test_report_generator.py`
  Output generation tests.
- `frontend/app/virtual-lab/page.tsx`
  Thin MVP page shell for the workflow.
- `frontend/components/virtual-lab/OverviewPanel.tsx`
  Overview screen.
- `frontend/components/virtual-lab/ConfirmationPanel.tsx`
  Confirmation screen.
- `frontend/components/virtual-lab/ReportPanel.tsx`
  Report screen.
- `frontend/components/virtual-lab/SourcePackageForm.tsx`
  Minimal upload + question input.

### Files to Modify

- `backend/api/virtual_lab.py`
  Replace in-memory-only MVP behavior with minimal file-backed flow.
- `backend/agents/virtual_lab.py`
  Narrow the current skeleton so it supports the MVP stages cleanly.
- `backend/schemas/__init__.py`
  Add only the fields needed for file-backed task state and confirmation.
- `backend/main.py`
  No functional change expected; only update if route wiring needs it.
- `frontend/lib/api.ts`
  Add virtual-lab API helpers for create, confirm, and fetch report.
- `frontend/app/page.tsx`
  Keep existing root intact; only link to the new thin page if needed.

### Files to Leave Alone in MVP

- `backend/harness/*`
- `backend/agents/base.py`
- `frontend/components/DAGView.tsx`
- `frontend/components/TracePanel.tsx`

These are outside the MVP loop and should not be pulled into this phase unless a blocker appears.

---

### Task 1: Lock the File-Backed Task Directory Contract

**Files:**
- Create: `backend/services/task_storage.py`
- Test: `backend/tests/test_task_storage.py`

- [ ] **Step 1: Write the failing tests**

```python
from pathlib import Path

from services.task_storage import TaskStorage


def test_create_task_directory_initializes_required_folders(tmp_path: Path):
    storage = TaskStorage(base_dir=tmp_path)

    task_dir = storage.create_task_dir("task-123")

    assert task_dir == tmp_path / "task-123"
    assert (task_dir / "sources").is_dir()
    assert (task_dir / "synthesis").is_dir()
    assert (task_dir / "research").is_dir()
    assert (task_dir / "outputs").is_dir()
    assert (task_dir / "task.json").is_file()


def test_update_task_manifest_persists_status_and_fields(tmp_path: Path):
    storage = TaskStorage(base_dir=tmp_path)
    storage.create_task_dir("task-123")

    storage.write_manifest(
        "task-123",
        {
            "task_id": "task-123",
            "status": "sources_ready",
            "query": "调研虚拟实验室竞品",
        },
    )

    manifest = storage.read_manifest("task-123")

    assert manifest["task_id"] == "task-123"
    assert manifest["status"] == "sources_ready"
    assert manifest["query"] == "调研虚拟实验室竞品"
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent/backend
.venv/bin/python -m pytest tests/test_task_storage.py -v
```

Expected:

```text
FAIL with ModuleNotFoundError or ImportError for services.task_storage
```

- [ ] **Step 3: Write minimal implementation**

```python
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class TaskStorage:
    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def create_task_dir(self, task_id: str) -> Path:
        task_dir = self.base_dir / task_id
        for name in ("sources", "synthesis", "research", "outputs"):
            (task_dir / name).mkdir(parents=True, exist_ok=True)
        manifest_path = task_dir / "task.json"
        if not manifest_path.exists():
            manifest_path.write_text("{}", encoding="utf-8")
        return task_dir

    def write_manifest(self, task_id: str, payload: dict[str, Any]) -> None:
        path = self.base_dir / task_id / "task.json"
        path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def read_manifest(self, task_id: str) -> dict[str, Any]:
        path = self.base_dir / task_id / "task.json"
        return json.loads(path.read_text(encoding="utf-8"))
```

- [ ] **Step 4: Run test to verify it passes**

Run:

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent/backend
.venv/bin/python -m pytest tests/test_task_storage.py -v
```

Expected:

```text
2 passed
```

- [ ] **Step 5: Commit**

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent
git add backend/services/task_storage.py backend/tests/test_task_storage.py
git commit -m "feat: add file-backed task storage"
```

---

### Task 2: Implement the Smallest Source Package Importer

**Files:**
- Create: `backend/services/source_importer.py`
- Test: `backend/tests/test_source_importer.py`
- Modify: `backend/schemas/__init__.py`

- [ ] **Step 1: Write the failing tests**

```python
from pathlib import Path

from services.source_importer import SourceImporter
from services.task_storage import TaskStorage


def test_import_source_package_writes_expected_files(tmp_path: Path):
    storage = TaskStorage(base_dir=tmp_path / "tasks")
    storage.create_task_dir("task-123")
    importer = SourceImporter(storage=storage)

    importer.import_package(
        task_id="task-123",
        meeting_notes="# 会议纪要",
        faq="# FAQ",
        deep_research="# 深度调研",
        links=["https://example.com/a"],
        research_questions=["老板到底要不要做完整实验库？"],
    )

    task_dir = tmp_path / "tasks" / "task-123" / "sources"
    assert (task_dir / "meeting-notes.md").read_text(encoding="utf-8") == "# 会议纪要"
    assert (task_dir / "faq.md").read_text(encoding="utf-8") == "# FAQ"
    assert (task_dir / "deep-research.md").read_text(encoding="utf-8") == "# 深度调研"
    assert "https://example.com/a" in (task_dir / "links.json").read_text(encoding="utf-8")
    assert "老板到底要不要做完整实验库？" in (task_dir / "research-questions.md").read_text(encoding="utf-8")


def test_import_source_package_updates_task_status(tmp_path: Path):
    storage = TaskStorage(base_dir=tmp_path / "tasks")
    storage.create_task_dir("task-123")
    storage.write_manifest("task-123", {"task_id": "task-123", "status": "draft"})
    importer = SourceImporter(storage=storage)

    importer.import_package(
        task_id="task-123",
        meeting_notes="# 会议纪要",
        faq="",
        deep_research="",
        links=[],
        research_questions=[],
    )

    manifest = storage.read_manifest("task-123")
    assert manifest["status"] == "sources_ready"
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent/backend
.venv/bin/python -m pytest tests/test_source_importer.py -v
```

Expected:

```text
FAIL with ModuleNotFoundError or ImportError for services.source_importer
```

- [ ] **Step 3: Write minimal implementation**

```python
from __future__ import annotations

import json

from services.task_storage import TaskStorage


class SourceImporter:
    def __init__(self, storage: TaskStorage):
        self.storage = storage

    def import_package(
        self,
        task_id: str,
        meeting_notes: str,
        faq: str,
        deep_research: str,
        links: list[str],
        research_questions: list[str],
    ) -> None:
        task_dir = self.storage.create_task_dir(task_id)
        sources_dir = task_dir / "sources"

        (sources_dir / "meeting-notes.md").write_text(meeting_notes, encoding="utf-8")
        (sources_dir / "faq.md").write_text(faq, encoding="utf-8")
        (sources_dir / "deep-research.md").write_text(deep_research, encoding="utf-8")
        (sources_dir / "links.json").write_text(
            json.dumps(links, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        (sources_dir / "research-questions.md").write_text(
            "\n".join(f"- {question}" for question in research_questions),
            encoding="utf-8",
        )

        manifest = self.storage.read_manifest(task_id)
        manifest["status"] = "sources_ready"
        self.storage.write_manifest(task_id, manifest)
```

- [ ] **Step 4: Run test to verify it passes**

Run:

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent/backend
.venv/bin/python -m pytest tests/test_source_importer.py -v
```

Expected:

```text
2 passed
```

- [ ] **Step 5: Commit**

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent
git add backend/services/source_importer.py backend/tests/test_source_importer.py
git commit -m "feat: add source package importer"
```

---

### Task 3: Build the One Confirmation Checkpoint

**Files:**
- Create: `backend/services/source_synthesizer.py`
- Test: `backend/tests/test_source_synthesizer.py`
- Modify: `backend/api/virtual_lab.py`

- [ ] **Step 1: Write the failing tests**

```python
from pathlib import Path

from services.source_importer import SourceImporter
from services.source_synthesizer import SourceSynthesizer
from services.task_storage import TaskStorage


def test_synthesizer_writes_evidence_open_questions_and_plan(tmp_path: Path):
    storage = TaskStorage(base_dir=tmp_path / "tasks")
    storage.create_task_dir("task-123")
    storage.write_manifest("task-123", {"task_id": "task-123", "status": "draft"})
    SourceImporter(storage=storage).import_package(
        task_id="task-123",
        meeting_notes="# 会议纪要\n老板要看虚拟实验室方向",
        faq="# FAQ\nNOBOOK 面向 K12",
        deep_research="# 深度调研\nPhET 交互强",
        links=["https://example.com"],
        research_questions=["第一版要不要做完整实验库？"],
    )
    synthesizer = SourceSynthesizer(storage=storage)

    synthesizer.summarize(task_id="task-123")

    synthesis_dir = tmp_path / "tasks" / "task-123" / "synthesis"
    assert (synthesis_dir / "evidence-map.json").is_file()
    assert (synthesis_dir / "requirements-summary.md").is_file()
    assert (synthesis_dir / "open-questions.md").is_file()
    assert (synthesis_dir / "research-plan.md").is_file()


def test_synthesizer_moves_task_to_needs_confirmation(tmp_path: Path):
    storage = TaskStorage(base_dir=tmp_path / "tasks")
    storage.create_task_dir("task-123")
    storage.write_manifest("task-123", {"task_id": "task-123", "status": "sources_ready"})
    synthesizer = SourceSynthesizer(storage=storage)

    task_dir = tmp_path / "tasks" / "task-123" / "sources"
    (task_dir / "meeting-notes.md").write_text("# 会议纪要", encoding="utf-8")
    (task_dir / "faq.md").write_text("# FAQ", encoding="utf-8")
    (task_dir / "deep-research.md").write_text("# 深度调研", encoding="utf-8")
    (task_dir / "links.json").write_text("[]", encoding="utf-8")
    (task_dir / "research-questions.md").write_text("", encoding="utf-8")

    synthesizer.summarize(task_id="task-123")

    manifest = storage.read_manifest("task-123")
    assert manifest["status"] == "needs_confirmation"
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent/backend
.venv/bin/python -m pytest tests/test_source_synthesizer.py -v
```

Expected:

```text
FAIL with ModuleNotFoundError or ImportError for services.source_synthesizer
```

- [ ] **Step 3: Write minimal implementation**

```python
from __future__ import annotations

import json

from services.task_storage import TaskStorage


class SourceSynthesizer:
    def __init__(self, storage: TaskStorage):
        self.storage = storage

    def summarize(self, task_id: str) -> None:
        task_dir = self.storage.create_task_dir(task_id)
        sources_dir = task_dir / "sources"
        synthesis_dir = task_dir / "synthesis"

        meeting_notes = (sources_dir / "meeting-notes.md").read_text(encoding="utf-8")
        faq = (sources_dir / "faq.md").read_text(encoding="utf-8")
        deep_research = (sources_dir / "deep-research.md").read_text(encoding="utf-8")
        research_questions = (sources_dir / "research-questions.md").read_text(encoding="utf-8")

        evidence_map = {
            "sources": [
                {"name": "meeting-notes", "summary": meeting_notes[:120]},
                {"name": "faq", "summary": faq[:120]},
                {"name": "deep-research", "summary": deep_research[:120]},
            ]
        }
        (synthesis_dir / "evidence-map.json").write_text(
            json.dumps(evidence_map, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        (synthesis_dir / "requirements-summary.md").write_text(
            "## 老板需求\n- 先明确虚拟实验室方向\n",
            encoding="utf-8",
        )
        (synthesis_dir / "open-questions.md").write_text(
            "## 待验证问题\n"
            + (research_questions or "- 第一版是否只做一个实验闭环\n"),
            encoding="utf-8",
        )
        (synthesis_dir / "research-plan.md").write_text(
            "## 建议调研计划\n- 先调研 NOBOOK / PhET / 希沃\n- 围绕单次实验学习闭环整理证据\n",
            encoding="utf-8",
        )

        manifest = self.storage.read_manifest(task_id)
        manifest["status"] = "needs_confirmation"
        self.storage.write_manifest(task_id, manifest)
```

- [ ] **Step 4: Run test to verify it passes**

Run:

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent/backend
.venv/bin/python -m pytest tests/test_source_synthesizer.py -v
```

Expected:

```text
2 passed
```

- [ ] **Step 5: Commit**

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent
git add backend/services/source_synthesizer.py backend/tests/test_source_synthesizer.py backend/api/virtual_lab.py
git commit -m "feat: add source digestion confirmation step"
```

---

### Task 4: Generate the Two Required Outputs Only

**Files:**
- Create: `backend/services/report_generator.py`
- Test: `backend/tests/test_report_generator.py`
- Modify: `backend/agents/virtual_lab.py`

- [ ] **Step 1: Write the failing tests**

```python
from pathlib import Path

from services.report_generator import ReportGenerator
from services.task_storage import TaskStorage


def test_report_generator_writes_research_draft_and_final_report(tmp_path: Path):
    storage = TaskStorage(base_dir=tmp_path / "tasks")
    task_dir = storage.create_task_dir("task-123")
    storage.write_manifest(
        "task-123",
        {"task_id": "task-123", "status": "researching", "query": "调研虚拟实验室竞品"},
    )

    synthesis_dir = task_dir / "synthesis"
    research_dir = task_dir / "research"
    synthesis_dir.mkdir(exist_ok=True)
    research_dir.mkdir(exist_ok=True)
    (synthesis_dir / "requirements-summary.md").write_text("## 老板需求\n- 验证方向\n", encoding="utf-8")
    (synthesis_dir / "open-questions.md").write_text("## 待验证问题\n- 先聚焦一个实验闭环\n", encoding="utf-8")
    (research_dir / "product-analysis.md").write_text("## 产品判断\n- NOBOOK 流程完整\n", encoding="utf-8")
    (research_dir / "technical-feasibility.md").write_text("## 技术可行性\n- 2D Web 足够\n", encoding="utf-8")

    generator = ReportGenerator(storage=storage)
    generator.generate(task_id="task-123")

    outputs_dir = task_dir / "outputs"
    assert (outputs_dir / "research-draft.md").is_file()
    assert (outputs_dir / "final-report.md").is_file()
    assert "NOBOOK" in (outputs_dir / "research-draft.md").read_text(encoding="utf-8")


def test_report_generator_updates_report_ready_status(tmp_path: Path):
    storage = TaskStorage(base_dir=tmp_path / "tasks")
    task_dir = storage.create_task_dir("task-123")
    storage.write_manifest(
        "task-123",
        {"task_id": "task-123", "status": "researching", "query": "调研虚拟实验室竞品"},
    )
    (task_dir / "synthesis" / "requirements-summary.md").write_text("ok", encoding="utf-8")
    (task_dir / "synthesis" / "open-questions.md").write_text("ok", encoding="utf-8")
    (task_dir / "research" / "product-analysis.md").write_text("ok", encoding="utf-8")
    (task_dir / "research" / "technical-feasibility.md").write_text("ok", encoding="utf-8")

    ReportGenerator(storage=storage).generate(task_id="task-123")

    manifest = storage.read_manifest("task-123")
    assert manifest["status"] == "report_ready"
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent/backend
.venv/bin/python -m pytest tests/test_report_generator.py -v
```

Expected:

```text
FAIL with ModuleNotFoundError or ImportError for services.report_generator
```

- [ ] **Step 3: Write minimal implementation**

```python
from __future__ import annotations

from services.task_storage import TaskStorage


class ReportGenerator:
    def __init__(self, storage: TaskStorage):
        self.storage = storage

    def generate(self, task_id: str) -> None:
        task_dir = self.storage.create_task_dir(task_id)
        synthesis_dir = task_dir / "synthesis"
        research_dir = task_dir / "research"
        outputs_dir = task_dir / "outputs"

        requirements = (synthesis_dir / "requirements-summary.md").read_text(encoding="utf-8")
        open_questions = (synthesis_dir / "open-questions.md").read_text(encoding="utf-8")
        product_analysis = (research_dir / "product-analysis.md").read_text(encoding="utf-8")
        technical = (research_dir / "technical-feasibility.md").read_text(encoding="utf-8")

        draft = (
            "# 结构化调研底稿\n\n"
            + requirements
            + "\n\n"
            + open_questions
            + "\n\n"
            + product_analysis
            + "\n\n"
            + technical
        )
        final_report = (
            "# 正式报告\n\n"
            "## 当前判断\n"
            + product_analysis
            + "\n\n## 技术可行性\n"
            + technical
        )

        (outputs_dir / "research-draft.md").write_text(draft, encoding="utf-8")
        (outputs_dir / "final-report.md").write_text(final_report, encoding="utf-8")

        manifest = self.storage.read_manifest(task_id)
        manifest["status"] = "report_ready"
        self.storage.write_manifest(task_id, manifest)
```

- [ ] **Step 4: Run test to verify it passes**

Run:

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent/backend
.venv/bin/python -m pytest tests/test_report_generator.py -v
```

Expected:

```text
2 passed
```

- [ ] **Step 5: Commit**

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent
git add backend/services/report_generator.py backend/tests/test_report_generator.py
git commit -m "feat: generate research draft and final report"
```

---

### Task 5: Keep the UI Thin and Stop at Three Views

**Files:**
- Create: `frontend/app/virtual-lab/page.tsx`
- Create: `frontend/components/virtual-lab/OverviewPanel.tsx`
- Create: `frontend/components/virtual-lab/ConfirmationPanel.tsx`
- Create: `frontend/components/virtual-lab/ReportPanel.tsx`
- Create: `frontend/components/virtual-lab/SourcePackageForm.tsx`
- Modify: `frontend/lib/api.ts`

- [ ] **Step 1: Write the failing frontend API contract test as a TypeScript compile expectation**

```typescript
export interface VirtualLabTask {
  task_id: string;
  status: "draft" | "sources_ready" | "needs_confirmation" | "researching" | "draft_ready" | "report_ready" | "failed";
  query: string;
  competitors: string[];
  experiment_topic: string;
}

export interface VirtualLabReport {
  task_id: string;
  title: string;
  markdown_report: string;
}
```

The concrete check in this repository is the page compile: the new page must build cleanly against `frontend/lib/api.ts`.

- [ ] **Step 2: Run build to verify it fails before the new page and API helpers exist**

Run:

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent/frontend
npm run build
```

Expected:

```text
FAIL after adding imports for missing virtual-lab helpers or components
```

- [ ] **Step 3: Write the minimal implementation**

Use a single page with a small internal state machine:

- `idle`
- `needs_confirmation`
- `report_ready`

The components should do only this:

- `SourcePackageForm`
  collect:
  - meeting notes
  - FAQ
  - deep research
  - links
  - research questions
- `OverviewPanel`
  show:
  - evidence summary from `evidence-map.json`
  - open questions
  - current judgment
  - stage
- `ConfirmationPanel`
  show:
  - competitors
  - research questions
  - plan summary
  - continue button
- `ReportPanel`
  render:
  - research draft
  - final report

Add matching helpers in `frontend/lib/api.ts`:

```typescript
export async function createVirtualLabTask(data: {
  query: string;
  competitors: string[];
  experimentTopic: string;
  focusDimensions: string[];
  useDemo: boolean;
}) {
  const res = await fetch(`${API_BASE}/api/virtual-lab/tasks`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      query: data.query,
      competitors: data.competitors,
      experiment_topic: data.experimentTopic,
      focus_dimensions: data.focusDimensions,
      use_demo: data.useDemo,
    }),
  });

  if (!res.ok) {
    throw new Error(`Failed to create virtual lab task: ${res.status}`);
  }

  return res.json();
}

export async function getVirtualLabReport(taskId: string) {
  const res = await fetch(`${API_BASE}/api/virtual-lab/tasks/${taskId}/report`);
  if (!res.ok) {
    throw new Error(`Failed to get virtual lab report: ${res.status}`);
  }
  return res.json();
}
```

- [ ] **Step 4: Run build to verify it passes**

Run:

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent/frontend
npm run build
```

Expected:

```text
Build succeeds with the new page and components
```

- [ ] **Step 5: Commit**

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent
git add frontend/app/virtual-lab/page.tsx frontend/components/virtual-lab frontend/lib/api.ts
git commit -m "feat: add thin virtual lab studio UI"
```

---

### Task 6: Wire the Smallest End-to-End API Flow

**Files:**
- Modify: `backend/api/virtual_lab.py`
- Modify: `backend/services/source_importer.py`
- Modify: `backend/services/source_synthesizer.py`
- Modify: `backend/services/report_generator.py`
- Modify: `backend/tests/test_virtual_lab_research.py`

- [ ] **Step 1: Write the failing integration test for the minimum closed loop**

```python
from fastapi.testclient import TestClient

from main import app


def test_virtual_lab_mvp_closed_loop_generates_outputs_after_confirmation():
    client = TestClient(app)

    created = client.post(
        "/api/virtual-lab/tasks",
        json={
            "query": "调研虚拟物理实验室竞品",
            "competitors": ["NOBOOK", "PhET"],
            "experiment_topic": "初中电学：让小灯泡亮起来",
            "focus_dimensions": ["产品定位", "交互功能"],
            "use_demo": False,
        },
    )
    assert created.status_code == 200

    # After source import + synthesis, task should stop for confirmation.
    payload = created.json()
    assert payload["status"] == "needs_confirmation"

    confirm = client.post(f"/api/virtual-lab/tasks/{payload['task_id']}/confirm")
    assert confirm.status_code == 200

    report = client.get(f"/api/virtual-lab/tasks/{payload['task_id']}/report")
    assert report.status_code == 200
    assert "正式报告" in report.json()["markdown_report"]
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent/backend
.venv/bin/python -m pytest tests/test_virtual_lab_research.py -v
```

Expected:

```text
FAIL because the non-demo path and confirm endpoint are not implemented yet
```

- [ ] **Step 3: Write minimal implementation**

Implementation constraints:

- `POST /api/virtual-lab/tasks`
  - create task dir
  - import package
  - run synthesizer
  - stop at `needs_confirmation`
- `POST /api/virtual-lab/tasks/{task_id}/confirm`
  - write confirmed scope into manifest
  - generate minimal research artifacts
  - run report generator
  - return current status
- `GET /api/virtual-lab/tasks/{task_id}/report`
  - read `outputs/final-report.md`
  - read `outputs/research-draft.md`
  - return both

Minimal research artifacts may be written by the existing `VirtualLabResearchEngine` as a non-LLM fallback implementation, but the artifacts must be saved into `research/` instead of held only in memory.

- [ ] **Step 4: Run tests to verify the closed loop passes**

Run:

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent/backend
.venv/bin/python -m pytest tests/test_virtual_lab_research.py tests/test_task_storage.py tests/test_source_importer.py tests/test_source_synthesizer.py tests/test_report_generator.py -v
```

Expected:

```text
All tests pass
```

- [ ] **Step 5: Commit**

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent
git add backend/api/virtual_lab.py backend/agents/virtual_lab.py backend/tests
git commit -m "feat: complete light decision studio mvp loop"
```

---

## Spec Coverage Check

- Local-first workflow:
  Covered by Tasks 1, 2, 3, 4, and 6.
- Package-based input:
  Covered by Task 2.
- One confirmation checkpoint:
  Covered by Tasks 3 and 6.
- Two-layer output:
  Covered by Task 4.
- Thin UI with overview, confirmation, and report:
  Covered by Task 5.
- File-backed source of truth:
  Covered by Tasks 1 through 6.

No spec section is intentionally deferred in this MVP plan. Feishu integration, multi-user support, and heavy UI are excluded on purpose.

## Scope Guardrails

- Do not add live SSE progress streaming to the MVP unless the new thin UI cannot function without it.
- Do not add generic file-upload infrastructure beyond what one local source package needs.
- Do not add editing workflows for reports in phase one.
- Do not redesign the legacy landing/demo pages as part of this plan.
- Do not expand the confirmation checkpoint into a multi-step wizard.

## Verification Commands

Backend:

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent/backend
.venv/bin/python -m pytest tests -v
```

Frontend:

```bash
cd /Users/helenahe/Documents/物理实验室/competitive-analysis-agent/frontend
npm run build
```

Manual acceptance:

1. Create one local virtual-lab task with a minimal source package.
2. Confirm the task stops at `needs_confirmation`.
3. Confirm the confirmation action moves the task to `report_ready`.
4. Open the report page and verify both draft and final report render.
5. Inspect the task directory on disk and verify `sources/`, `synthesis/`, `research/`, `outputs/`, and `task.json` all exist.
