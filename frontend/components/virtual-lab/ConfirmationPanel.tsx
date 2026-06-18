import type { VirtualLabTask } from "@/lib/api";

interface ConfirmationPanelProps {
  task: VirtualLabTask;
  onConfirm: () => Promise<void>;
  isConfirming: boolean;
}

export default function ConfirmationPanel({
  task,
  onConfirm,
  isConfirming,
}: ConfirmationPanelProps) {
  return (
    <section className="rounded-xl border border-surface-800 bg-surface-900/70 p-5">
      <div className="flex items-center justify-between gap-4">
        <div>
          <h2 className="text-lg font-semibold">确认节点</h2>
          <p className="mt-1 text-sm text-surface-400">
            资料已消化完成，现在只保留一次人工确认，再进入正式产出。
          </p>
        </div>
        <button
          onClick={() => void onConfirm()}
          disabled={isConfirming}
          className="rounded-lg bg-primary-600 px-4 py-2 text-sm font-medium text-white disabled:cursor-not-allowed disabled:opacity-60"
        >
          {isConfirming ? "正在生成报告..." : "确认并继续"}
        </button>
      </div>

      <div className="mt-4 grid gap-4 md:grid-cols-2">
        <div className="rounded-lg border border-surface-800 bg-surface-950/60 p-4">
          <div className="text-xs uppercase text-surface-500">本次竞品</div>
          <ul className="mt-2 space-y-1 text-sm text-surface-200">
            {task.competitors.map((item) => (
              <li key={item}>- {item}</li>
            ))}
          </ul>
        </div>
        <div className="rounded-lg border border-surface-800 bg-surface-950/60 p-4">
          <div className="text-xs uppercase text-surface-500">判断路径</div>
          <ul className="mt-2 space-y-1 text-sm text-surface-200">
            {task.research_loop.slice(0, 4).map((item) => (
              <li key={item}>- {item}</li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}
