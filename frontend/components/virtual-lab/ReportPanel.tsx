import type { VirtualLabReport } from "@/lib/api";

interface ReportPanelProps {
  report: VirtualLabReport;
}

function MarkdownBlock({
  title,
  content,
}: {
  title: string;
  content: string;
}) {
  return (
    <div className="rounded-lg border border-surface-800 bg-surface-950/60 p-4">
      <h3 className="text-sm font-semibold text-surface-200">{title}</h3>
      <pre className="mt-3 overflow-x-auto whitespace-pre-wrap text-sm leading-6 text-surface-300">
        {content}
      </pre>
    </div>
  );
}

export default function ReportPanel({ report }: ReportPanelProps) {
  return (
    <section className="grid gap-4 lg:grid-cols-2">
      <MarkdownBlock title="结构化调研底稿" content={report.research_draft} />
      <MarkdownBlock title="正式报告" content={report.markdown_report} />
    </section>
  );
}
