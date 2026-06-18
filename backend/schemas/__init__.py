"""
竞品知识 Schema - 基于 Pydantic v2 的结构化数据模型

参考：
- Anthropic "Building Effective AI Agents" - 结构化输出模式
- TradingAgents - 多层分析数据模型
- 行业标准竞品报告结构（Crayon/Klue/Kompyte）
"""
from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class AgentRole(str, Enum):
    ORCHESTRATOR = "orchestrator"
    COLLECTOR = "collector"
    ANALYST = "analyst"
    WRITER = "writer"
    REVIEWER = "reviewer"
    CITATION = "citation"


class TaskStatus(str, Enum):
    DRAFT = "draft"
    SOURCES_READY = "sources_ready"
    NEEDS_CONFIRMATION = "needs_confirmation"
    RESEARCHING = "researching"
    DRAFT_READY = "draft_ready"
    REPORT_READY = "report_ready"
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    REVIEWING = "reviewing"
    REVISION_NEEDED = "revision_needed"


class CompetitiveAdvantage(str, Enum):
    STRONG = "strong"
    MODERATE = "moderate"
    WEAK = "weak"
    UNKNOWN = "unknown"


class SourceCitation(BaseModel):
    """溯源引用 - 确保每条结论有据可查"""
    citation_id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    url: str
    title: str
    snippet: str = Field(description="引用的原文片段")
    accessed_at: datetime = Field(default_factory=datetime.now)
    reliability_score: float = Field(default=0.5, ge=0.0, le=1.0)
    agent_id: str = Field(description="采集该信息的 Agent ID")


class CompetitorProfile(BaseModel):
    """竞品企业画像"""
    name: str
    website: str = ""
    description: str = ""
    founded: Optional[str] = None
    headquarters: Optional[str] = None
    funding: Optional[str] = None
    employee_count: Optional[str] = None
    key_products: list[str] = Field(default_factory=list)
    citations: list[SourceCitation] = Field(default_factory=list)


class ProductFeature(BaseModel):
    """产品功能对比项"""
    feature_name: str
    category: str = ""
    description: str = ""
    competitive_advantage: CompetitiveAdvantage = CompetitiveAdvantage.UNKNOWN
    competitor_scores: dict[str, str] = Field(
        default_factory=dict,
        description="各竞品在该功能上的评分/描述",
    )
    evidence: list[SourceCitation] = Field(default_factory=list)


class SWOTItem(BaseModel):
    """SWOT 分析单项"""
    content: str
    evidence: list[SourceCitation] = Field(default_factory=list)


class SWOTAnalysis(BaseModel):
    """SWOT 分析"""
    strengths: list[SWOTItem] = Field(default_factory=list)
    weaknesses: list[SWOTItem] = Field(default_factory=list)
    opportunities: list[SWOTItem] = Field(default_factory=list)
    threats: list[SWOTItem] = Field(default_factory=list)


class MarketPosition(BaseModel):
    """市场定位分析"""
    market_share: Optional[str] = None
    target_audience: str = ""
    pricing_model: str = ""
    key_differentiators: list[str] = Field(default_factory=list)
    market_trends: list[str] = Field(default_factory=list)
    citations: list[SourceCitation] = Field(default_factory=list)


class AgentDecisionLog(BaseModel):
    """Agent 决策日志 - 可观测性核心"""
    log_id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    agent_id: str
    agent_role: AgentRole
    timestamp: datetime = Field(default_factory=datetime.now)
    action: str = Field(description="Agent 执行的动作")
    reasoning: str = Field(description="Agent 的推理过程")
    tool_calls: list[dict] = Field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0
    duration_ms: int = 0
    result_summary: str = ""
    error: Optional[str] = None


class ReviewFeedback(BaseModel):
    """审查反馈 - 交叉审查闭环"""
    reviewer_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    overall_score: float = Field(ge=0.0, le=10.0)
    accuracy_score: float = Field(ge=0.0, le=10.0)
    completeness_score: float = Field(ge=0.0, le=10.0)
    citation_score: float = Field(ge=0.0, le=10.0)
    issues: list[str] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)
    approved: bool = False


class CompetitiveReport(BaseModel):
    """最终结构化竞品报告"""
    report_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    created_at: datetime = Field(default_factory=datetime.now)
    query: str = Field(description="用户原始分析需求")

    executive_summary: str = ""
    competitors: list[CompetitorProfile] = Field(default_factory=list)
    feature_comparison: list[ProductFeature] = Field(default_factory=list)
    market_analysis: MarketPosition = Field(default_factory=MarketPosition)
    swot_analyses: dict[str, SWOTAnalysis] = Field(
        default_factory=dict,
        description="每个竞品的 SWOT 分析",
    )
    recommendations: list[str] = Field(default_factory=list)

    all_citations: list[SourceCitation] = Field(default_factory=list)
    agent_traces: list[AgentDecisionLog] = Field(default_factory=list)
    review_history: list[ReviewFeedback] = Field(default_factory=list)

    markdown_report: str = Field(default="", description="Markdown 格式的完整报告正文")
    total_tokens_used: int = 0
    total_duration_ms: int = 0


class DAGNode(BaseModel):
    """DAG 节点"""
    node_id: str
    agent_role: AgentRole
    task_description: str
    status: TaskStatus = TaskStatus.PENDING
    dependencies: list[str] = Field(default_factory=list)
    output: Optional[dict] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class DAGPlan(BaseModel):
    """DAG 执行计划"""
    plan_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    query: str
    nodes: list[DAGNode] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)


class AnalysisTask(BaseModel):
    """分析任务"""
    task_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    query: str
    competitors: list[str] = Field(default_factory=list)
    industry: str = ""
    focus_areas: list[str] = Field(default_factory=list)
    status: TaskStatus = TaskStatus.PENDING
    error_message: str = ""
    dag_plan: Optional[DAGPlan] = None
    report: Optional[CompetitiveReport] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


DEFAULT_VIRTUAL_LAB_RESEARCH_LOOP = [
    "进入实验",
    "理解目标",
    "实验操作",
    "即时反馈",
    "现象观察",
    "结论沉淀",
    "数据回收",
    "付费预留",
]


class VirtualLabResearchTask(BaseModel):
    """虚拟实验室竞品调研任务"""
    task_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    query: str = Field(description="用户原始调研需求")
    competitors: list[str] = Field(default_factory=list)
    experiment_topic: str = "初中电学：让小灯泡亮起来"
    focus_dimensions: list[str] = Field(default_factory=list)
    research_loop: list[str] = Field(
        default_factory=lambda: list(DEFAULT_VIRTUAL_LAB_RESEARCH_LOOP)
    )
    status: TaskStatus = TaskStatus.DRAFT
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class CompetitorProductProfile(BaseModel):
    """虚拟实验室竞品产品画像"""
    name: str
    positioning: str = ""
    target_users: list[str] = Field(default_factory=list)
    scenarios: list[str] = Field(default_factory=list)
    interaction_notes: list[str] = Field(default_factory=list)
    ai_data_pricing_notes: list[str] = Field(default_factory=list)
    evidence_level: str = "待验证"


class ExperimentLearningLoop(BaseModel):
    """单次实验学习闭环拆解"""
    experiment_topic: str
    steps: list[str] = Field(default_factory=lambda: list(DEFAULT_VIRTUAL_LAB_RESEARCH_LOOP))
    strongest_reference: str = ""
    weakest_gap: str = ""


class TechnicalFeasibility(BaseModel):
    """技术底座可行性判断"""
    recommended_stack: list[str] = Field(default_factory=list)
    implementation_notes: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    solo_mvp_fit: str = "谨慎"


class VirtualLabResearchReport(BaseModel):
    """虚拟实验室竞品调研报告"""
    report_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    task_id: str
    title: str
    query: str
    competitors: list[CompetitorProductProfile] = Field(default_factory=list)
    experiment_loop: ExperimentLearningLoop
    technical_feasibility: TechnicalFeasibility
    agent_outputs: dict[str, str] = Field(default_factory=dict)
    recommended_mvp_scope: dict[str, list[str]] = Field(default_factory=dict)
    evidence_policy: list[str] = Field(default_factory=list)
    markdown_report: str = ""
    created_at: datetime = Field(default_factory=datetime.now)
