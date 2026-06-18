# 虚拟实验室竞品调研 Agent 框架适配判断

日期：2026-06-17

分支：`codex/virtual-lab-adaptation`

## 结论

这个仓库可以作为“虚拟实验室竞品调研 Agent”的工程底座，但建议只复用它的后端多 Agent 架构和可观测能力，不建议原样复用它当前的前端交互和 6 Agent 业务分工。

更适合当前项目的方向是：

```text
FastAPI API
+ 多 Agent 协作引擎
+ ToolRegistry 工具注册
+ SharedMemory 黑板式上下文
+ EventBus / SSE 过程追踪
+ Markdown 报告输出
= 虚拟实验室竞品调研助手后端框架
```

## 可以复用的部分

1. `backend/agents`
   - 已有 Orchestrator-Worker 多 Agent 协作模式。
   - 适合改造成“项目总助理 + 技术底座调研助手 + 横向竞品功能调研助手”。

2. `backend/harness`
   - `runtime.py` 提供 Agent 执行循环。
   - `context.py` 提供 SharedMemory，可用于沉淀调研中间结果。
   - `capability.py` 提供 MCP 风格工具注册，适合后续接入 GitHub、网页抓取、飞书文档。
   - `governance.py` 提供权限、审计和 token 预算概念。
   - `surface.py` 提供 DAG 和 EventBus，可用于前端或飞书里展示 Agent 执行进度。

3. `backend/api`
   - 已有任务创建、任务状态、报告获取、trace 获取、SSE 事件流接口。
   - 可以改造成竞品调研任务 API。

4. `schemas`
   - Pydantic v2 的结构化报告模型值得保留。
   - 需要从通用竞品分析 Schema 改成教育产品/虚拟实验室专用 Schema。

## 不建议直接复用的部分

1. 当前 6 Agent 分工过重
   - 原框架是比赛项目，默认 `Orchestrator / Collector / Analyst / Writer / Reviewer / Citation`。
   - 对单人两个月 MVP 来说，第一版建议收敛成 3 个角色：
     - 项目总助理
     - 技术底座调研助手
     - 横向竞品功能调研助手

2. 当前前端 API 协议不完全对齐
   - 后端创建任务返回 `task_id`。
   - 前端当前读取 `task.id`。
   - 后端 SSE 事件是 `node_started / node_completed / done`。
   - 前端当前等待 `agent_status / trace / report`。
   - 所以前端能 build，但真实任务流需要先对齐事件协议。

3. 真实联网调研能力需要加强
   - 当前主要工具是 DuckDuckGo HTML 搜索和网页抓取。
   - 适合 demo，但做严肃调研时需要增加来源可信度、失败重试、引用证据标注、人工确认。

4. MiniMax 绑定较深
   - 代码使用 Anthropic SDK 兼容接口调用 MiniMax。
   - 可以保留兼容层，但应抽象成 `LLMProvider`，避免后续换模型时全局改代码。

## 建议改造后的最小架构

```text
用户/飞书 Agent
  |
  v
POST /api/research/tasks
  |
  v
Project Lead Agent
  |-- 读取老板需求、会议纪要、当前项目约束
  |-- 生成调研任务分解
  |
  +--> Product Competitor Agent
  |      - NOBOOK / PhET / 希沃 / 校果
  |      - 产品定位、目标人群、使用场景、交互、AI、数据、付费
  |
  +--> Technical Foundation Agent
         - GitHub / 技术栈 / 开源实现 / 单人两个月可行性

  |
  v
Lead Agent 汇总
  |
  v
Markdown / 飞书文档 / 本地 project plan
```

## 第一版不要做

1. 不做完整 6 Agent 平台。
2. 不做复杂账号、权限、团队协作后台。
3. 不做自动发送汇报给老板。
4. 不做全量竞品库。
5. 不做多行业通用竞品系统。

第一版只做“虚拟实验室项目竞品调研”这个窄场景。

## 第一阶段改造任务

1. 新增虚拟实验室专用 Prompt
   - `PROJECT_LEAD_PROMPT`
   - `TECHNICAL_FOUNDATION_PROMPT`
   - `PRODUCT_COMPETITOR_PROMPT`

2. 新增虚拟实验室专用 Schema
   - `VirtualLabResearchTask`
   - `CompetitorProductProfile`
   - `ExperimentLearningLoop`
   - `TechnicalFeasibility`
   - `VirtualLabResearchReport`

3. 收敛 Agent 编排
   - 从 6 Agent 改成 3 Agent。
   - 保留 reviewer/citation 的思路，但第一版作为 Lead Agent 内部检查，不单独开 Agent。

4. 对齐 API 和前端事件
   - 创建任务统一返回 `task_id`。
   - SSE 事件统一成：
     - `task_started`
     - `agent_started`
     - `agent_completed`
     - `evidence_collected`
     - `report_ready`
     - `task_failed`

5. 增加调研来源分级
   - 官方网站
   - App 实测
   - GitHub / 官方文档
   - 媒体文章
   - 社媒用户评论
   - 推测 / 待验证

## 验证记录

已完成本地验证：

1. 克隆仓库成功。
2. 已创建分支：`codex/virtual-lab-adaptation`。
3. 后端依赖已通过 `uv` 安装到 Python 3.12 虚拟环境。
4. 后端 `main`、`settings`、`CreateTaskRequest` 可正常 import。
5. 后端 Python 编译检查通过。
6. FastAPI TestClient 检查：
   - `/api/health` 返回 200。
   - `/api/demos` 返回 3 个 demo。
   - `/api/tasks` demo 模式可创建任务。
7. 前端 `npm install` 成功。
8. 前端 `npm run build` 成功。

已发现问题：

1. 本机系统 `python3` 是 3.9.6，必须用 Python 3.12+。
2. 前后端真实任务事件协议需要对齐。
3. `npm audit` 报 2 个 moderate 漏洞，来自 Next 依赖链里的 PostCSS。
4. 项目没有测试目录，`make test` 当前不可作为有效基线。

## 推荐判断

推荐复用这个框架，但复用方式是“裁剪式复用”：

```text
保留：后端 Agent 引擎、Harness、API、SSE、报告结构
替换：Prompt、Schema、Agent 角色、前端任务协议、调研维度
暂缓：复杂 reviewer/citation 独立 Agent、正式数据库、多用户系统
```

最小可交付目标：

```text
输入：虚拟实验室竞品调研任务
过程：3 个 Agent 分工调研并输出可追踪事件
输出：一份带来源可信度标注的虚拟实验室竞品调研 Markdown 报告
后续：可导入飞书文档，由项目总助理收口成老板汇报
```

## 已启动的第一步实现

日期：2026-06-18

已在当前分支启动最小后端闭环：

1. 新增虚拟实验室专用 API：`/api/virtual-lab/tasks`。
2. 新增虚拟实验室调研报告 API：`/api/virtual-lab/tasks/{task_id}/report`。
3. 新增 3-Agent 骨架：
   - 项目总助理
   - 横向竞品功能调研助手
   - 技术底座调研助手
4. 新增虚拟实验室专用 Schema：
   - `VirtualLabResearchTask`
   - `CompetitorProductProfile`
   - `ExperimentLearningLoop`
   - `TechnicalFeasibility`
   - `VirtualLabResearchReport`
5. 新增测试覆盖最小闭环：
   - 创建虚拟实验室竞品调研任务
   - 获取包含 3-Agent 输出和 MVP 范围的报告

当前实现仍是 demo/skeleton 模式，暂不调用外部 LLM 和联网搜索，目的是先验证工程链路、接口形态和报告结构。

已验证：

```text
backend: 2 tests passed
frontend: npm run build passed
```
