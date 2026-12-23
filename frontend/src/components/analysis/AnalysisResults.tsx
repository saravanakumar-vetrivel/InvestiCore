import type { InvestigationReport } from "../../types/analysis";
import { FactsPanel } from "./FactsPanel";
import { TimelinePanel } from "./TimelinePanel";
import { ContradictionsPanel } from "./ContradictionsPanel";
import { HypothesesPanel } from "./HypothesesPanel";
import { QuestionsPanel } from "./QuestionsPanel";

export function AnalysisResults({ report }: { report: InvestigationReport }) {
  return (
    <div className="space-y-5">
      <section className="rounded-xl border border-violet-500/30 bg-navy-900 p-5">
        <h3 className="text-sm font-semibold uppercase tracking-wider text-violet-300">Investigation Summary</h3>
        <p className="mt-2 text-sm leading-relaxed text-slate-200">{report.summary}</p>
      </section>
      <div className="grid gap-5 lg:grid-cols-2">
        <FactsPanel facts={report.facts} />
        <TimelinePanel timeline={report.timeline} />
      </div>
      <ContradictionsPanel contradictions={report.contradictions} />
      <HypothesesPanel hypotheses={report.hypotheses} />
      <QuestionsPanel questions={report.follow_up_questions} limitations={report.limitations} />
    </div>
  );
}
