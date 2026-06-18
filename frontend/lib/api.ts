const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export type VirtualLabTaskStatus =
  | "draft"
  | "sources_ready"
  | "needs_confirmation"
  | "researching"
  | "draft_ready"
  | "report_ready"
  | "failed";

export interface Task {
  id: string;
  status: "pending" | "running" | "completed" | "failed";
  query: string;
  competitors: string[];
  industry: string;
  focus_areas: string[];
  created_at: string;
}

export interface Report {
  id: string;
  task_id: string;
  content: string;
  citations: Citation[];
  created_at: string;
}

export interface Citation {
  id: string;
  ref_id: string;
  title: string;
  url: string;
  source: string;
}

export interface TraceEntry {
  id: string;
  task_id: string;
  agent: string;
  action: string;
  reasoning: string;
  tool_calls: string[];
  tokens: number;
  duration: number;
  timestamp: string;
}

export interface VirtualLabTask {
  task_id: string;
  status: VirtualLabTaskStatus;
  query: string;
  competitors: string[];
  experiment_topic: string;
  research_loop: string[];
}

export interface VirtualLabReport {
  task_id: string;
  status: VirtualLabTaskStatus;
  research_draft: string;
  markdown_report: string;
}

export interface CreateVirtualLabTaskInput {
  query: string;
  competitors: string[];
  experimentTopic: string;
  focusDimensions: string[];
  meetingNotes: string;
  faq: string;
  deepResearch: string;
  links: string[];
  researchQuestions: string[];
  useDemo?: boolean;
}

export async function createTask(data: {
  query: string;
  competitors: string[];
  industry: string;
  focusAreas: string[];
}): Promise<Task> {
  const res = await fetch(`${API_BASE}/api/tasks`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      query: data.query,
      competitors: data.competitors,
      industry: data.industry,
      focus_areas: data.focusAreas,
    }),
  });

  if (!res.ok) {
    throw new Error(`Failed to create task: ${res.status}`);
  }

  return res.json();
}

export async function getTask(taskId: string): Promise<Task> {
  const res = await fetch(`${API_BASE}/api/tasks/${taskId}`);
  if (!res.ok) {
    throw new Error(`Failed to get task: ${res.status}`);
  }
  return res.json();
}

export async function getReport(taskId: string): Promise<Report> {
  const res = await fetch(`${API_BASE}/api/tasks/${taskId}/report`);
  if (!res.ok) {
    throw new Error(`Failed to get report: ${res.status}`);
  }
  return res.json();
}

export async function getTraces(taskId: string): Promise<TraceEntry[]> {
  const res = await fetch(`${API_BASE}/api/tasks/${taskId}/traces`);
  if (!res.ok) {
    throw new Error(`Failed to get traces: ${res.status}`);
  }
  return res.json();
}

export function streamEvents(taskId: string): EventSource {
  return new EventSource(`${API_BASE}/api/tasks/${taskId}/events`);
}

export async function createVirtualLabTask(
  data: CreateVirtualLabTaskInput
): Promise<VirtualLabTask> {
  const res = await fetch(`${API_BASE}/api/virtual-lab/tasks`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      query: data.query,
      competitors: data.competitors,
      experiment_topic: data.experimentTopic,
      focus_dimensions: data.focusDimensions,
      meeting_notes: data.meetingNotes,
      faq: data.faq,
      deep_research: data.deepResearch,
      links: data.links,
      research_questions: data.researchQuestions,
      use_demo: data.useDemo ?? false,
    }),
  });

  if (!res.ok) {
    throw new Error(`Failed to create virtual lab task: ${res.status}`);
  }

  return res.json();
}

export async function confirmVirtualLabTask(
  taskId: string
): Promise<VirtualLabTask> {
  const res = await fetch(`${API_BASE}/api/virtual-lab/tasks/${taskId}/confirm`, {
    method: "POST",
  });

  if (!res.ok) {
    throw new Error(`Failed to confirm virtual lab task: ${res.status}`);
  }

  return res.json();
}

export async function getVirtualLabReport(
  taskId: string
): Promise<VirtualLabReport> {
  const res = await fetch(`${API_BASE}/api/virtual-lab/tasks/${taskId}/report`);

  if (!res.ok) {
    throw new Error(`Failed to get virtual lab report: ${res.status}`);
  }

  return res.json();
}
