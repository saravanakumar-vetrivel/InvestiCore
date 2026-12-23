import type { HypothesisItem } from "../../types/analysis";
export function HypothesesPanel({ hypotheses }: { hypotheses: HypothesisItem[] }) {
  return (
    <section className="rounded-xl border border-slate-800 bg-navy-900 p-5">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="text-base font-semibold text-white">Possible Hypotheses</h3>
        <span className="rounded bg-violet-500/15 px-2 py-0.5 text-[11px] font-medium text-violet-300">Unverified Hypothesis</span>
      </div>
      <div className="space-y-3">
        {hypotheses.map((h, i) => (
          <div key={i} className="rounded-lg border border-slate-800 bg-navy-950 p-4">
            <div className="flex items-center justify-between gap-2">
              <p className="text-sm font-medium text-white">{h.explanation}</p>
              <span className="rounded bg-slate-800 px-2 py-0.5 text-xs capitalize text-slate-300">Fit: {h.confidence}</span>
            </div>
            {h.missing_information.length > 0 && (
              <p className="mt-2 text-xs text-slate-400">Missing info: {h.missing_information.join("; ")}</p>
            )}
          </div>
        ))}
      </div>
    </section>
  );
}
