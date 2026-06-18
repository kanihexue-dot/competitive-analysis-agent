"""
虚拟实验室竞品调研引擎。

第一阶段只实现可验证的 3-Agent 骨架，不调用外部模型，保证 API、Schema
和报告结构先形成最小闭环。
"""
from __future__ import annotations

from schemas import (
    CompetitorProductProfile,
    ExperimentLearningLoop,
    TechnicalFeasibility,
    VirtualLabResearchReport,
    VirtualLabResearchTask,
)


class VirtualLabResearchEngine:
    """虚拟实验室项目的 3-Agent 调研骨架。"""

    def analyze_demo(self, task: VirtualLabResearchTask) -> VirtualLabResearchReport:
        product_output = self._product_competitor_output(task)
        technical_output = self._technical_foundation_output(task)
        lead_output = self._project_lead_output(task)

        competitors = [
            self._build_competitor_profile(name) for name in task.competitors
        ]

        experiment_loop = ExperimentLearningLoop(
            experiment_topic=task.experiment_topic,
            steps=task.research_loop,
            strongest_reference="NOBOOK 适合作为完整实验流程参考，PhET 适合作为交互和现象反馈参考。",
            weakest_gap="当前项目不能第一版复制完整实验库，必须聚焦一个实验闭环。",
        )

        technical_feasibility = TechnicalFeasibility(
            recommended_stack=[
                "Next.js 或 React 横屏网页",
                "Canvas/SVG 2D 交互",
                "规则引擎判断电路连接",
                "本地 JSON 记录实验过程",
                "Markdown/飞书文档输出调研报告",
            ],
            implementation_notes=[
                "第一版用规则模拟，不上完整物理引擎。",
                "优先实现拖拽器材、导线连接、即时反馈和结论页。",
                "AI 能力先做错误解释和报告生成，不做自由聊天。",
            ],
            risks=[
                "如果范围扩成实验库，两个月单人不够。",
                "如果要求 3D 或高精度物理，工程复杂度会明显上升。",
                "竞品公开资料不完整，需要区分实测、公开资料和推测。",
            ],
            solo_mvp_fit="适合做演示级 MVP，不适合直接做正式平台。",
        )

        report = VirtualLabResearchReport(
            task_id=task.task_id,
            title=f"虚拟实验室竞品调研：{task.experiment_topic}",
            query=task.query,
            competitors=competitors,
            experiment_loop=experiment_loop,
            technical_feasibility=technical_feasibility,
            agent_outputs={
                "project_lead": lead_output,
                "product_competitor": product_output,
                "technical_foundation": technical_output,
            },
            recommended_mvp_scope={
                "do": [
                    "一个横屏平板网页 Demo",
                    "一个初中电学实验闭环",
                    "拖拽器材和连接导线",
                    "即时错误反馈",
                    "实验结论和轻量数据记录",
                ],
                "do_not": [
                    "完整实验库",
                    "正式教师后台",
                    "复杂 3D 物理引擎",
                    "多学校多班级权限系统",
                    "自动商业化支付系统",
                ],
            },
            evidence_policy=[
                "官方资料优先",
                "App 实测单独标注",
                "媒体和社媒只作辅助证据",
                "推测内容必须标为待验证",
            ],
        )
        report.markdown_report = self._build_markdown_report(task, report)
        return report

    def _build_competitor_profile(self, name: str) -> CompetitorProductProfile:
        normalized = name.lower()
        if "nobook" in normalized or "nb" == normalized:
            return CompetitorProductProfile(
                name=name,
                positioning="K12 虚拟实验平台，适合作为完整流程和实验库标杆。",
                target_users=["学生", "老师", "学校"],
                scenarios=["课堂演示", "课后练习", "实验复习"],
                interaction_notes=["器材拖拽", "参数调节", "实验现象反馈"],
                ai_data_pricing_notes=["关注报告、老师端数据和按学段/学科付费"],
                evidence_level="公开资料 + 待 App 实测",
            )
        if "phet" in normalized:
            return CompetitorProductProfile(
                name=name,
                positioning="免费互动仿真实验，适合作为交互体验和现象反馈标杆。",
                target_users=["学生", "老师", "自学用户"],
                scenarios=["概念理解", "自由探索", "课堂辅助"],
                interaction_notes=["自由拖拽", "参数即时变化", "低门槛探索"],
                ai_data_pricing_notes=["免费为主，弱老师端和商业化闭环"],
                evidence_level="公开资料 + 可在线实测",
            )
        if "希沃" in name:
            return CompetitorProductProfile(
                name=name,
                positioning="课堂教学软硬件生态，适合作为老师授课场景参考。",
                target_users=["老师", "学校"],
                scenarios=["课堂大屏", "教学资源调用", "班级授课"],
                interaction_notes=["强调课堂展示和教学资源整合"],
                ai_data_pricing_notes=["关注 B 端采购、学校场景和教学数据"],
                evidence_level="待验证",
            )
        return CompetitorProductProfile(
            name=name,
            positioning="待通过竞品调研确认定位。",
            target_users=["待验证"],
            scenarios=["待验证"],
            interaction_notes=["待验证"],
            ai_data_pricing_notes=["待验证"],
            evidence_level="待验证",
        )

    def _project_lead_output(self, task: VirtualLabResearchTask) -> str:
        return (
            "项目总助理判断：第一阶段应把调研收口到一个学生完成一次实验学习的闭环，"
            f"以“{task.experiment_topic}”作为 MVP 验证对象。老板沟通时重点确认产品定位、"
            "目标人群、使用场景、AI 边界、数据价值和付费预留。"
        )

    def _product_competitor_output(self, task: VirtualLabResearchTask) -> str:
        competitors = "、".join(task.competitors) or "NOBOOK、PhET、希沃、校果"
        return (
            f"横向竞品功能调研：围绕 {competitors}，优先拆解进入实验、理解目标、"
            "实验操作、即时反馈、现象观察、结论沉淀、数据回收和付费预留。"
        )

    def _technical_foundation_output(self, task: VirtualLabResearchTask) -> str:
        return (
            "技术底座调研：单人两个月建议采用 2D Web 规则模拟，先实现拖拽、连线、"
            "规则判断和轻量数据记录；暂缓 3D、高精度物理引擎和正式多用户后端。"
        )

    def _build_markdown_report(
        self,
        task: VirtualLabResearchTask,
        report: VirtualLabResearchReport,
    ) -> str:
        competitor_lines = "\n".join(
            f"- **{competitor.name}**：{competitor.positioning}"
            for competitor in report.competitors
        )
        loop_lines = "\n".join(f"{idx}. {step}" for idx, step in enumerate(task.research_loop, 1))
        do_lines = "\n".join(f"- {item}" for item in report.recommended_mvp_scope["do"])
        do_not_lines = "\n".join(f"- {item}" for item in report.recommended_mvp_scope["do_not"])
        evidence_lines = "\n".join(f"- {item}" for item in report.evidence_policy)

        return f"""# {report.title}

## 调研问题

{task.query}

## 竞品对象

{competitor_lines}

## 最小学习闭环

{loop_lines}

## 3-Agent 初步结论

### 项目总助理

{report.agent_outputs["project_lead"]}

### 横向竞品功能调研助手

{report.agent_outputs["product_competitor"]}

### 技术底座调研助手

{report.agent_outputs["technical_foundation"]}

## 推荐 MVP 范围

### 做

{do_lines}

### 不做

{do_not_lines}

## 证据规则

{evidence_lines}
"""
