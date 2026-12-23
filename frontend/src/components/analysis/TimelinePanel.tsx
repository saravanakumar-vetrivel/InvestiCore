import type { TimelineEvent } from "../../types/analysis";
import { formatDate } from "../../utils/formatDate";
export function TimelinePanel({ timeline }: { timeline: TimelineEvent[] }) {
  return (
    <section className="rounded-xl border border-slate-800 bg-navy-900 p-5">
      <h3 className="mb-3 text-base font-semibold text-white">Chronological Timeline</h3>
      <div className="space-y-3 border-l-2 border-violet-500/40 pl-4">
        {timeline.map((ev, i) => (
          <div key={i}>
            <span className="text-xs font-semibold text-violet-300">{ev.timestamp ? formatDate(ev.timestamp) : "Undated Event"}</span>
            <p className="mt-0.5 text-sm text-slate-200">{ev.event}</p>
          </div>
        ))}
      </div>
    </section>
  );
}
