import type { VirtualLabTask } from "@/lib/api";

interface OverviewPanelProps {
  task: VirtualLabTask | null;
}

export default function OverviewPanel({ task }: OverviewPanelProps) {
  if (!task) {
    return (
      <section className="rounded-xl border border-surface-800 bg-surface-900/70 p-5">
        <h2 className="text-lg font-semibold">项目总览</h2>
        <p className="mt-2 text-sm text-surface-400">
          先导入资料包，系统会整理证据和待验证问题，再停在一次确认节点。
        </p>
      </section>
    );
  }

  return (
    <section className="rounded-xl border border-surface-800 bg-surface-900/70 p-5">
      <div className="flex items-center justify-between gap-4">
        <div>
          <h2 className="text-lg font-semibold">项目总览</h2>
          <p className="mt-1 text-sm text-surface-400">{task.query}</p>
        </div>
        <span className="rounded-full border border-primary-500/40 bg-primary-500/10 px-3 py-1 text-xs text-primary-200">
          {task.status}
        </span>
      </div>

      <div className="mt-4 grid gap-4 md:grid-cols-3">
        <div className="rounded-lg border border-surface-800 bg-surface-950/60 p-4">
          <div className="text-xs uppercase text-surface-500">竞品范围</div>
          <div className="mt-2 text-sm text-surface-200">
            {task.competitors.join("、") || "待补充"}
          </div>
        </div>
        <div className="rounded-lg border border-surface-800 bg-surface-950/60 p-4">
          <div className="text-xs uppercase text-surface-500">实验主题</div>
          <div className="mt-2 text-sm text-surface-200">{task.experiment_topic}</div>
        </div>
        <div className="rounded-lg border border-surface-800 bg-surface-950/60 p-4">
          <div className="text-xs uppercase text-surface-500">最小闭环</div>
          <div className="mt-2 text-sm text-surface-200">
            {task.research_loop[0]} {"->"} {task.research_loop[1]} {"->"}{" "}
            {task.research_loop[2]}
          </div>
        </div>
      </div>
    </section>
  );
}
