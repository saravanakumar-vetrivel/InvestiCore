export function QuestionsPanel({ questions, limitations }: { questions: string[]; limitations: string[] }) {
  return (
    <div className="grid gap-4 md:grid-cols-2">
      <section className="rounded-xl border border-slate-800 bg-navy-900 p-5">
        <h3 className="mb-3 text-base font-semibold text-white">Follow-Up Questions</h3>
        <ul className="list-disc space-y-1.5 pl-5 text-sm text-slate-300">{questions.map((q, i) => <li key={i}>{q}</li>)}</ul>
      </section>
      <section className="rounded-xl border border-slate-800 bg-navy-900 p-5">
        <h3 className="mb-3 text-base font-semibold text-white">Limitations & Gaps</h3>
        <ul className="list-disc space-y-1.5 pl-5 text-sm text-slate-400">{limitations.map((l, i) => <li key={i}>{l}</li>)}</ul>
      </section>
    </div>
  );
}
