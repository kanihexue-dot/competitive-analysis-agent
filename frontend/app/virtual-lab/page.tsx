"use client";

import { useMemo, useState } from "react";

import ConfirmationPanel from "@/components/virtual-lab/ConfirmationPanel";
import OverviewPanel from "@/components/virtual-lab/OverviewPanel";
import ReportPanel from "@/components/virtual-lab/ReportPanel";
import SourcePackageForm from "@/components/virtual-lab/SourcePackageForm";
import {
  confirmVirtualLabTask,
  createVirtualLabTask,
  getVirtualLabReport,
  type CreateVirtualLabTaskInput,
  type VirtualLabReport,
  type VirtualLabTask,
} from "@/lib/api";

type UiState = "idle" | "needs_confirmation" | "report_ready";

export default function VirtualLabPage() {
  const [task, setTask] = useState<VirtualLabTask | null>(null);
  const [report, setReport] = useState<VirtualLabReport | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isConfirming, setIsConfirming] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const uiState = useMemo<UiState>(() => {
    if (report) {
      return "report_ready";
    }
    if (task?.status === "needs_confirmation") {
      return "needs_confirmation";
    }
    return "idle";
  }, [report, task]);

  async function handleCreateTask(data: CreateVirtualLabTaskInput) {
    setIsSubmitting(true);
    setError(null);
    try {
      const created = await createVirtualLabTask(data);
      setTask(created);
      setReport(null);
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "创建任务失败");
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleConfirm() {
    if (!task) {
      return;
    }

    setIsConfirming(true);
    setError(null);
    try {
      const confirmed = await confirmVirtualLabTask(task.task_id);
      setTask(confirmed);
      const nextReport = await getVirtualLabReport(task.task_id);
      setReport(nextReport);
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "生成报告失败");
    } finally {
      setIsConfirming(false);
    }
  }

  return (
    <main className="min-h-screen bg-surface-950 px-6 py-8 text-surface-100">
      <div className="mx-auto max-w-6xl space-y-6">
        <header className="space-y-2">
          <div className="text-sm uppercase tracking-wide text-primary-300">
            Light Decision Studio
          </div>
          <h1 className="text-3xl font-semibold">虚拟实验室最小闭环</h1>
          <p className="max-w-3xl text-sm text-surface-400">
            导入资料包，停在一次确认，再生成结构化调研底稿和正式报告。
          </p>
        </header>

        <OverviewPanel task={task} />

        {error ? (
          <div className="rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-200">
            {error}
          </div>
        ) : null}

        {uiState === "idle" ? (
          <section className="rounded-xl border border-surface-800 bg-surface-900/70 p-5">
            <h2 className="text-lg font-semibold">资料包导入</h2>
            <p className="mt-1 text-sm text-surface-400">
              先把已有纪要、FAQ、深度调研和待验证问题一起喂进去。
            </p>
            <div className="mt-4">
              <SourcePackageForm
                onSubmit={handleCreateTask}
                isSubmitting={isSubmitting}
              />
            </div>
          </section>
        ) : null}

        {uiState === "needs_confirmation" && task ? (
          <ConfirmationPanel
            task={task}
            onConfirm={handleConfirm}
            isConfirming={isConfirming}
          />
        ) : null}

        {uiState === "report_ready" && report ? <ReportPanel report={report} /> : null}
      </div>
    </main>
  );
}
