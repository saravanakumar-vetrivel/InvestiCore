import type { ContradictionItem } from "../../types/analysis";
export function ContradictionsPanel({ contradictions }: { contradictions: ContradictionItem[] }) {
  return (
    <section className="rounded-xl border border-amber-500/30 bg-navy-900 p-5">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="text-base font-semibold text-amber-300">Discrepancies & Contradictions</h3>
        <span className="rounded bg-amber-500/15 px-2 py-0.5 text-[11px] font-medium text-amber-300">AI Inference</span>
      </div>
      {contradictions.length === 0 ? (
        <p className="text-sm text-slate-400">No direct contradictions detected.</p>
      ) : (
        <div className="space-y-3">
          {contradictions.map((c, i) => (
            <div key={i} className="rounded-lg border border-amber-500/20 bg-navy-950 p-3">
              <p className="text-sm font-medium text-white">{c.description}</p>
              <p className="mt-1 text-xs text-slate-400">{c.explanation}</p>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
