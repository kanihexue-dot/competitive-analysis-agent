# Light Decision Studio Design

## What This Is

This project is a lightweight, local-first research shell for the virtual lab competitive-analysis workflow. It is not a heavy operations console, not a general-purpose research platform, and not a Feishu-integrated product in phase one. Its job is simple: ingest a package of existing materials, help the user clarify what is known and unknown, pause once for confirmation, then produce both a structured internal draft and a boss-readable final report.

The key design choice is that files are the source of truth and the UI is a thin decision surface. The UI exists to make progress legible and confirmations easy; it does not own hidden workflow state.

## Scope

### Building

- A local-first `Light Decision Studio`
- Package-based input: notes, FAQs, prior reports, links, and user-added research questions
- One confirmation checkpoint after source digestion
- Two-layer output:
  - structured research draft
  - final report for boss communication
- A thin interface with:
  - overview page
  - confirmation page
  - report page
- File-backed task directories that preserve all important intermediate outputs

### Not Building

- A heavy dashboard or freeform workbench
- A full project-management system
- Multi-user collaboration
- Feishu import/export in phase one
- Auto-sending reports or messages
- A general-purpose industry research platform
- A complex drag-and-drop canvas UI
- Hidden in-memory workflow state that cannot be reconstructed from files

## Core Product Shape

The product shape is a `Light Decision Studio`.

It should feel like a small local decision desk, not a backend admin system. The user should be able to understand the current task at a glance:

- what evidence already exists
- what is still unverified
- what the current working judgment is
- whether the task is ready to move into formal research

The most important screen is the overview page, and its primary emphasis is `evidence and open verification questions`, not workflow administration.

## Workflow

The complete phase-one flow has five steps.

### 1. Import Source Package

Input:

- meeting notes
- FAQ documents
- prior deep-research documents
- competitor links
- user-supplied research questions

Output:

- a local task directory with organized source files
- a task manifest describing the package contents

Purpose:

- freeze the source pool before interpretation starts
- avoid losing material across later steps

### 2. Digest Sources

Input:

- the source package

Output:

- evidence map
- boss-requirements summary
- open verification questions
- suggested research plan

Purpose:

- clarify what is already known
- clarify what still needs verification
- produce the only manual confirmation checkpoint in the workflow

### 3. Confirm Direction

Input:

- evidence map
- requirements summary
- open questions
- suggested research plan

Output:

- a confirmed research scope

The confirmation should explicitly lock:

- competitors to analyze
- core research questions
- MVP judgment lens
- out-of-scope items for this run

Purpose:

- stop bad assumptions early
- ensure the system does not invest heavily in the wrong direction

### 4. Run Formal Research

Input:

- confirmed scope

Output:

- structured internal research artifacts:
  - competitor comparison
  - product judgments
  - technical feasibility notes
  - evidence gaps

Purpose:

- create a traceable intermediate layer that can be reviewed, edited, and reused

### 5. Generate Final Outputs

Input:

- source digestion outputs
- formal research outputs

Output:

- structured research draft
- final boss-readable report

Purpose:

- separate internal working material from final communication
- ensure the final report is grounded in already-saved evidence and judgments

## UI Structure

The UI should remain intentionally small.

### 1. Overview Page

This is the first screen and the main screen.

Its most prominent blocks should be:

- evidence overview
- open verification questions
- current working judgment
- current task stage

This page is not meant to display every raw source. It is meant to answer whether the task is ready to proceed.

### 2. Confirmation Page

This page appears only once, after source digestion.

It should let the user confirm:

- analysis targets
- research questions
- suggested research plan
- explicitly deferred scope

After confirmation, the task can move into formal research.

### 3. Report Page

This page displays the two output layers:

- structured research draft
- final report

It is a reader, not a heavy editor.

### Startup Entry

There is no separate heavy “create task” experience. The overview page can include a small input area for:

- importing the source package
- adding supplementary research questions

The effective flow is:

`entry -> overview -> confirmation -> report`

## File Structure

Each task should live in its own local directory. The directory layout should preserve the distinction between raw inputs, interpreted synthesis, formal research, and final outputs.

```text
task/
  sources/
    meeting-notes.md
    faq.md
    deep-research.md
    links.json
  synthesis/
    evidence-map.json
    requirements-summary.md
    open-questions.md
    research-plan.md
  research/
    competitor-matrix.json
    technical-feasibility.md
    product-analysis.md
  outputs/
    research-draft.md
    final-report.md
  task.json
```

### Directory Roles

- `sources/`
  Raw materials supplied to the task
- `synthesis/`
  The outputs of source digestion and pre-research judgment
- `research/`
  The outputs of formal research after confirmation
- `outputs/`
  The user-facing deliverables
- `task.json`
  The task manifest and current state snapshot

This structure is intentionally simple so phase-two Feishu integration can later sync from `outputs/` without redesigning the workflow core.

## System Boundaries

The system should be split into a few clear components.

### Importer

Responsibility:

- receive the source package
- normalize and save inputs into the task directory

Non-responsibility:

- no judgment
- no research conclusions

### Synthesizer

Responsibility:

- read `sources/`
- produce:
  - evidence map
  - requirements summary
  - open questions
  - suggested research plan

Non-responsibility:

- no final report
- no hidden confirmation logic

### Research Runner

Responsibility:

- execute formal research only after confirmation
- save structured findings into `research/`

### Report Generator

Responsibility:

- convert synthesis + research into:
  - structured research draft
  - final report

Constraint:

- it should organize existing judgments, not invent a separate conclusion layer

### Thin Studio UI

Responsibility:

- display current task state
- surface the confirmation step
- render draft and report outputs

Constraint:

- the UI must not hold unique business state
- everything important must exist in files first

## Data Flow

The complete data flow is:

`source package -> Importer -> Synthesizer -> user confirmation -> Research Runner -> Report Generator -> UI rendering`

Two architectural rules must hold:

1. Files are the source of truth.
2. The UI is a thin read/trigger layer.

If these rules hold, later Feishu integration only changes the outer input/output surfaces rather than the workflow core.

## State Model

Phase one only needs seven task states:

- `draft`
- `sources_ready`
- `needs_confirmation`
- `researching`
- `draft_ready`
- `report_ready`
- `failed`

### State Intent

- `draft`
  Task shell exists, but no meaningful work has started
- `sources_ready`
  Source package has been imported
- `needs_confirmation`
  Digestion is complete; user must confirm direction
- `researching`
  Formal research is running
- `draft_ready`
  Structured research draft exists
- `report_ready`
  Final report exists
- `failed`
  A stage failed, but prior outputs are preserved

This state model is intentionally small. Its purpose is to make progress legible without turning the product into a workflow engine.

## Error Handling

Phase one should focus on recoverable errors only.

### Source Problems

Examples:

- missing files
- malformed files
- unreachable links

Handling:

- record the issue in synthesis outputs or task logs
- continue unless a critical required input is missing

### Insufficient Judgment Confidence

Examples:

- weak evidence
- unclear scope
- unstable conclusions

Handling:

- stop at `needs_confirmation`
- do not continue automatically

### Partial Research Failure

Examples:

- one competitor lacks usable public evidence
- one technical source fails

Handling:

- continue with partial results when possible
- mark missing evidence explicitly in the draft

### Report Generation Failure

Handling:

- preserve all `research/` outputs
- do not roll back completed steps
- leave `outputs/` incomplete and visible as such

### Error Principles

- never fail silently
- never overwrite useful intermediate outputs
- never hide uncertainty behind false confidence

## Validation

Validation should happen at two levels.

### Engineering Validation

Each core component should have minimal tests:

- Importer:
  source package is written correctly into the task directory
- Synthesizer:
  evidence map, requirements summary, open questions, and research plan are generated
- Report Generator:
  research draft and final report are generated from saved task artifacts

### Workflow Acceptance

Use a real virtual-lab source package and confirm five outcomes:

1. The package imports successfully.
2. The system stops correctly at the confirmation checkpoint.
3. The evidence map and open questions are actually useful.
4. The structured draft is traceable back to prior artifacts.
5. The final report is usable for boss communication.

If all five are true, phase one is successful.

## Chosen Direction

The approved direction is:

- local-first
- package-based input
- one confirmation checkpoint after source digestion
- two-layer output: research draft + final report
- light, not heavy
- decision-oriented, not dashboard-oriented
- file-backed, not UI-state-backed

This is intentionally a small, disciplined product. The value comes from making judgment clearer and more reusable, not from building a complex interface.
