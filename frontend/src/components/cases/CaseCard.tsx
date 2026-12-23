import { Link } from "react-router-dom";
import { FileText, Clock } from "lucide-react";
import type { CaseItem } from "../../types/case";
import { formatDate } from "../../utils/formatDate";

const statusColors: Record<string, string> = {
  not_started: "bg-slate-800 text-slate-300",
  queued: "bg-blue-500/20 text-blue-300",
  processing: "bg-cyan-500/20 text-cyan-300",
  completed: "bg-emerald-500/20 text-emerald-300",
  failed: "bg-red-500/20 text-red-300",
};

export function CaseCard({ item }: { item: CaseItem }) {
  return (
    <Link to={`/cases/${item.id}`} className="block rounded-xl border border-slate-800 bg-navy-900 p-5 transition hover:border-violet-500/60">
      <div className="flex items-start justify-between gap-3">
        <h3 className="text-base font-semibold text-white">{item.title}</h3>
        <span className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${statusColors[item.analysis_status] || statusColors.not_started}`}>
          {item.analysis_status.replace("_", " ")}
        </span>
      </div>
      <p className="mt-2 line-clamp-2 text-sm text-slate-400">{item.description}</p>
      <div className="mt-4 flex items-center gap-4 text-xs text-slate-500">
        <span className="flex items-center gap-1"><FileText className="h-3.5 w-3.5" /> {item.evidence_count} evidence</span>
        <span className="flex items-center gap-1"><Clock className="h-3.5 w-3.5" /> {formatDate(item.created_at)}</span>
      </div>
    </Link>
  );
}
