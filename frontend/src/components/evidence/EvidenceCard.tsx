import { Film, Mic } from "lucide-react";
import type { EvidenceItem } from "../../types/evidence";
import { formatDate } from "../../utils/formatDate";

export function EvidenceCard({ item }: { item: EvidenceItem }) {
  const isVideo = item.media_content_type?.startsWith("video/");
  const isAudio = item.media_content_type?.startsWith("audio/");

  return (
    <div className="rounded-xl border border-slate-800 bg-navy-900 p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span className="inline-flex items-center gap-1 rounded bg-cyan-500/15 px-2 py-0.5 text-xs font-medium text-cyan-300">
          {isVideo && <Film className="h-3 w-3" />}
          {isAudio && <Mic className="h-3 w-3" />}
          {item.evidence_type.replace("_", " ")}
        </span>
        <span className="font-mono text-[11px] text-slate-500">ID: {item.id.slice(0, 8)}</span>
      </div>
      <h4 className="mt-2 text-sm font-semibold text-white">{item.source_label}</h4>
      <p className="mt-1 text-sm text-slate-300">{item.content}</p>

      {item.media_url && isVideo && (
        <div className="mt-3 overflow-hidden rounded-lg border border-slate-800 bg-black">
          <video controls className="max-h-56 w-full" src={item.media_url} />
          <p className="px-2 py-1 text-[11px] text-slate-400">{item.media_filename}</p>
        </div>
      )}

      {item.media_url && isAudio && (
        <div className="mt-3 rounded-lg border border-slate-800 bg-navy-950 p-2.5">
          <audio controls className="w-full" src={item.media_url} />
          <p className="mt-1 text-[11px] text-slate-400">{item.media_filename}</p>
        </div>
      )}

      <p className="mt-3 text-xs text-slate-500">Observed: {formatDate(item.observed_at)}</p>
    </div>
  );
}
