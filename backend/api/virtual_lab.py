"""
虚拟实验室竞品调研 API。

本路由提供本地文件驱动的最小闭环：
创建任务 -> 导入资料 -> 资料消化 -> 等待确认 -> 生成研究产物与最终报告。
"""
from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from config import settings
from schemas import TaskStatus
from services.report_generator import ReportGenerator
from services.source_importer import SourceImporter
from services.source_synthesizer import SourceSynthesizer
from services.task_storage import TaskStorage

router = APIRouter(prefix="/virtual-lab", tags=["virtual-lab"])

TASKS_DIR = settings.data_dir / "virtual-lab-tasks"
_storage = TaskStorage(base_dir=TASKS_DIR)
_importer = SourceImporter(storage=_storage)
_synthesizer = SourceSynthesizer(storage=_storage)
_generator = ReportGenerator(storage=_storage)


class CreateVirtualLabTaskRequest(BaseModel):
    query: str = Field(description="虚拟实验室竞品调研需求")
    competitors: list[str] = Field(default_factory=list)
    experiment_topic: str = "初中电学：让小灯泡亮起来"
    focus_dimensions: list[str] = Field(default_factory=list)
    meeting_notes: str = ""
    faq: str = ""
    deep_research: str = ""
    links: list[str] = Field(default_factory=list)
    research_questions: list[str] = Field(default_factory=list)
    use_demo: bool = False


class VirtualLabTaskResponse(BaseModel):
    task_id: str
    status: str
    query: str
    competitors: list[str]
    experiment_topic: str
    research_loop: list[str]


class VirtualLabReportResponse(BaseModel):
    task_id: str
    status: str
    research_draft: str
    markdown_report: str


def _task_dir(task_id: str) -> Path:
    return TASKS_DIR / task_id


def _read_task_manifest(task_id: str) -> dict:
    task_dir = _task_dir(task_id)
    if not task_dir.is_dir():
        raise HTTPException(status_code=404, detail="Virtual lab task not found")
    return _storage.read_manifest(task_id)


def _build_task_response(manifest: dict) -> VirtualLabTaskResponse:
    return VirtualLabTaskResponse(
        task_id=manifest["task_id"],
        status=manifest["status"],
        query=manifest.get("query", ""),
        competitors=manifest.get("competitors", []),
        experiment_topic=manifest.get("experiment_topic", ""),
        research_loop=manifest.get("research_loop", []),
    )


def _seed_minimal_research_artifacts(task_id: str) -> None:
    task_dir = _storage.create_task_dir(task_id)
    research_dir = task_dir / "research"
    manifest = _storage.read_manifest(task_id)
    competitors = manifest.get("competitors", [])
    product_analysis = [
        "# Product Analysis",
        "",
        f"- 核心竞品：{'、'.join(competitors) if competitors else '待确认'}。",
        "- 第一版应聚焦一个实验闭环，优先保证反馈及时与课堂可跑通。",
    ]
    technical_feasibility = [
        "# Technical Feasibility",
        "",
        "- 采用 2D Web + 规则判断即可支撑 MVP。",
        "- 单节课内完成一次实验是当前最可行的上线粒度。",
    ]
    (research_dir / "product-analysis.md").write_text(
        "\n".join(product_analysis) + "\n",
        encoding="utf-8",
    )
    (research_dir / "technical-feasibility.md").write_text(
        "\n".join(technical_feasibility) + "\n",
        encoding="utf-8",
    )


@router.post("/tasks", response_model=VirtualLabTaskResponse)
async def create_virtual_lab_task(req: CreateVirtualLabTaskRequest):
    """创建虚拟实验室竞品调研任务，并停在确认节点。"""
    if req.use_demo:
        raise HTTPException(
            status_code=400,
            detail="Demo mode is not supported in the light decision studio MVP.",
        )

    task_id = str(uuid.uuid4())
    research_loop = [
        "进入实验",
        "理解目标",
        "实验操作",
        "即时反馈",
        "现象观察",
        "结论沉淀",
        "数据回收",
        "付费预留",
    ]
    manifest = {
        "task_id": task_id,
        "status": TaskStatus.DRAFT.value,
        "query": req.query,
        "competitors": req.competitors,
        "experiment_topic": req.experiment_topic,
        "focus_dimensions": req.focus_dimensions,
        "research_loop": research_loop,
    }
    _storage.write_manifest(task_id, manifest)
    _importer.import_package(
        task_id=task_id,
        meeting_notes=req.meeting_notes,
        faq=req.faq,
        deep_research=req.deep_research,
        links=req.links,
        research_questions=req.research_questions,
    )
    _synthesizer.summarize(task_id)

    return _build_task_response(_storage.read_manifest(task_id))


@router.post("/tasks/{task_id}/confirm", response_model=VirtualLabTaskResponse)
async def confirm_virtual_lab_task(task_id: str):
    """确认调研方向并生成最小闭环输出。"""
    manifest = _read_task_manifest(task_id)
    if manifest["status"] != TaskStatus.NEEDS_CONFIRMATION.value:
        raise HTTPException(
            status_code=400,
            detail="Virtual lab task is not ready for confirmation",
        )

    manifest["status"] = TaskStatus.RESEARCHING.value
    _storage.write_manifest(task_id, manifest)
    _seed_minimal_research_artifacts(task_id)
    _generator.generate(task_id)

    return _build_task_response(_storage.read_manifest(task_id))


@router.get("/tasks/{task_id}/report", response_model=VirtualLabReportResponse)
async def get_virtual_lab_report(task_id: str):
    """获取虚拟实验室竞品调研的双层输出。"""
    manifest = _read_task_manifest(task_id)
    if manifest["status"] != TaskStatus.REPORT_READY.value:
        raise HTTPException(status_code=404, detail="Virtual lab report not ready")

    outputs_dir = _task_dir(task_id) / "outputs"
    research_draft = (outputs_dir / "research-draft.md").read_text(encoding="utf-8")
    final_report = (outputs_dir / "final-report.md").read_text(encoding="utf-8")

    return VirtualLabReportResponse(
        task_id=task_id,
        status=manifest["status"],
        research_draft=research_draft,
        markdown_report=final_report,
    )


@router.get("/tasks")
async def list_virtual_lab_tasks():
    """列出虚拟实验室竞品调研任务。"""
    tasks = []
    if TASKS_DIR.exists():
        for task_dir in sorted(path for path in TASKS_DIR.iterdir() if path.is_dir()):
            manifest_path = task_dir / "task.json"
            if manifest_path.is_file():
                tasks.append(_storage.read_manifest(task_dir.name))
    return {"tasks": tasks}
