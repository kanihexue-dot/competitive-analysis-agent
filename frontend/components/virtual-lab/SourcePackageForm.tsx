"use client";

import { useState } from "react";
import { FileUp, Sparkles } from "lucide-react";

import type { CreateVirtualLabTaskInput } from "@/lib/api";

interface SourcePackageFormProps {
  onSubmit: (data: CreateVirtualLabTaskInput) => Promise<void>;
  isSubmitting: boolean;
}

const INITIAL_STATE: CreateVirtualLabTaskInput = {
  query: "调研虚拟物理实验室竞品",
  competitors: ["NOBOOK", "PhET"],
  experimentTopic: "初中电学：让小灯泡亮起来",
  focusDimensions: ["产品定位", "交互功能"],
  meetingNotes: "# 会议纪要\n老板要看一个最小实验闭环",
  faq: "# FAQ\nNOBOOK 更完整，PhET 更轻量",
  deepResearch: "# 深度调研\n优先对比交互与单次课堂适配",
  links: ["https://example.com/nobook", "https://example.com/phet"],
  researchQuestions: ["第一版该不该只做一个实验？"],
  useDemo: false,
};

export default function SourcePackageForm({
  onSubmit,
  isSubmitting,
}: SourcePackageFormProps) {
  const [form, setForm] = useState(INITIAL_STATE);
  const [importSummary, setImportSummary] = useState<string | null>(null);

  async function handleFilesSelected(event: React.ChangeEvent<HTMLInputElement>) {
    const files = Array.from(event.target.files ?? []);
    if (!files.length) {
      return;
    }

    const textFiles = await Promise.all(
      files.map(async (file) => ({
        name: file.name,
        content: await file.text(),
      })),
    );

    const nextValues: Partial<CreateVirtualLabTaskInput> = {};
    const consumedNames: string[] = [];

    for (const file of textFiles) {
      const lowerName = file.name.toLowerCase();

      if (lowerName.includes("faq")) {
        nextValues.faq = file.content;
        consumedNames.push(file.name);
        continue;
      }

      if (
        lowerName.includes("纪要") ||
        lowerName.includes("meeting") ||
        lowerName.includes("minutes")
      ) {
        nextValues.meetingNotes = file.content;
        consumedNames.push(file.name);
        continue;
      }

      if (
        lowerName.includes("调研") ||
        lowerName.includes("research") ||
        lowerName.includes("report")
      ) {
        nextValues.deepResearch = file.content;
        consumedNames.push(file.name);
      }
    }

    setForm((current) => ({ ...current, ...nextValues }));

    if (consumedNames.length) {
      setImportSummary(`已导入：${consumedNames.join("、")}`);
    } else {
      setImportSummary("已读取文件，但暂未匹配到 FAQ、会议纪要或深度调研，请手动粘贴或重命名文件后再试。");
    }

    event.target.value = "";
  }

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    await onSubmit(form);
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <section className="rounded-lg border border-dashed border-surface-700 bg-surface-950/60 p-4">
        <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
          <div className="space-y-1">
            <div className="flex items-center gap-2 text-sm font-medium text-surface-100">
              <FileUp className="h-4 w-4 text-primary-300" />
              选择资料包文件
            </div>
            <p className="text-sm text-surface-400">
              支持一次选择本地 `.md`、`.txt` 文件，按文件名自动填充到会议纪要、FAQ、深度调研。
            </p>
          </div>

          <label className="inline-flex cursor-pointer items-center justify-center rounded-lg border border-surface-700 bg-surface-900 px-4 py-2 text-sm font-medium text-surface-100 transition hover:border-primary-400 hover:text-white">
            <input
              type="file"
              accept=".md,.txt,text/markdown,text/plain"
              multiple
              className="sr-only"
              onChange={handleFilesSelected}
            />
            导入本地文件
          </label>
        </div>

        {importSummary ? (
          <div className="mt-3 flex items-start gap-2 rounded-lg border border-primary-500/20 bg-primary-500/10 px-3 py-2 text-sm text-primary-100">
            <Sparkles className="mt-0.5 h-4 w-4 shrink-0" />
            <span>{importSummary}</span>
          </div>
        ) : null}
      </section>

      <div className="grid gap-4 md:grid-cols-2">
        <label className="space-y-2">
          <span className="text-sm text-surface-300">调研目标</span>
          <input
            className="w-full rounded-lg border border-surface-700 bg-surface-900 px-3 py-2 text-sm"
            value={form.query}
            onChange={(event) =>
              setForm((current) => ({ ...current, query: event.target.value }))
            }
          />
        </label>
        <label className="space-y-2">
          <span className="text-sm text-surface-300">实验主题</span>
          <input
            className="w-full rounded-lg border border-surface-700 bg-surface-900 px-3 py-2 text-sm"
            value={form.experimentTopic}
            onChange={(event) =>
              setForm((current) => ({
                ...current,
                experimentTopic: event.target.value,
              }))
            }
          />
        </label>
      </div>

      <label className="space-y-2">
        <span className="text-sm text-surface-300">竞品列表（每行一个）</span>
        <textarea
          className="min-h-24 w-full rounded-lg border border-surface-700 bg-surface-900 px-3 py-2 text-sm"
          value={form.competitors.join("\n")}
          onChange={(event) =>
            setForm((current) => ({
              ...current,
              competitors: event.target.value
                .split("\n")
                .map((item) => item.trim())
                .filter(Boolean),
            }))
          }
        />
      </label>

      <div className="grid gap-4 lg:grid-cols-3">
        <label className="space-y-2">
          <span className="text-sm text-surface-300">会议纪要</span>
          <textarea
            className="min-h-40 w-full rounded-lg border border-surface-700 bg-surface-900 px-3 py-2 text-sm"
            value={form.meetingNotes}
            onChange={(event) =>
              setForm((current) => ({
                ...current,
                meetingNotes: event.target.value,
              }))
            }
          />
        </label>
        <label className="space-y-2">
          <span className="text-sm text-surface-300">FAQ</span>
          <textarea
            className="min-h-40 w-full rounded-lg border border-surface-700 bg-surface-900 px-3 py-2 text-sm"
            value={form.faq}
            onChange={(event) =>
              setForm((current) => ({ ...current, faq: event.target.value }))
            }
          />
        </label>
        <label className="space-y-2">
          <span className="text-sm text-surface-300">深度调研</span>
          <textarea
            className="min-h-40 w-full rounded-lg border border-surface-700 bg-surface-900 px-3 py-2 text-sm"
            value={form.deepResearch}
            onChange={(event) =>
              setForm((current) => ({
                ...current,
                deepResearch: event.target.value,
              }))
            }
          />
        </label>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <label className="space-y-2">
          <span className="text-sm text-surface-300">补充链接（每行一个）</span>
          <textarea
            className="min-h-24 w-full rounded-lg border border-surface-700 bg-surface-900 px-3 py-2 text-sm"
            value={form.links.join("\n")}
            onChange={(event) =>
              setForm((current) => ({
                ...current,
                links: event.target.value
                  .split("\n")
                  .map((item) => item.trim())
                  .filter(Boolean),
              }))
            }
          />
        </label>
        <label className="space-y-2">
          <span className="text-sm text-surface-300">待验证问题（每行一个）</span>
          <textarea
            className="min-h-24 w-full rounded-lg border border-surface-700 bg-surface-900 px-3 py-2 text-sm"
            value={form.researchQuestions.join("\n")}
            onChange={(event) =>
              setForm((current) => ({
                ...current,
                researchQuestions: event.target.value
                  .split("\n")
                  .map((item) => item.trim())
                  .filter(Boolean),
              }))
            }
          />
        </label>
      </div>

      <button
        type="submit"
        disabled={isSubmitting}
        className="rounded-lg bg-primary-600 px-4 py-2 text-sm font-medium text-white disabled:cursor-not-allowed disabled:opacity-60"
      >
        {isSubmitting ? "正在整理资料包..." : "开始整理"}
      </button>
    </form>
  );
}
