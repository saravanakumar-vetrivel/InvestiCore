import type { ExtractedFact } from "../../types/analysis";
export function FactsPanel({ facts }: { facts: ExtractedFact[] }) {
  return (
    <section className="rounded-xl border border-slate-800 bg-navy-900 p-5">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="text-base font-semibold text-white">Extracted Facts</h3>
        <span className="rounded bg-emerald-500/15 px-2 py-0.5 text-[11px] font-medium text-emerald-300">Source-Supported Fact</span>
      </div>
      <ul className="space-y-3">
        {facts.map((f, i) => (
          <li key={i} className="rounded-lg border border-slate-800 bg-navy-950 p-3 text-sm text-slate-200">
            <p>{f.fact}</p>
            <div className="mt-2 flex flex-wrap gap-1.5">
              {f.evidence_ids.map((id) => <span key={id} className="rounded bg-slate-800 px-2 py-0.5 font-mono text-[11px] text-cyan-300">{id.slice(0, 8)}</span>)}
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}
