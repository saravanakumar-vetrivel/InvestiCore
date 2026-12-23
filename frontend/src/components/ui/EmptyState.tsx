import type { ReactNode } from "react";
export function EmptyState({ title, subtitle, action }: { title: string; subtitle: string; action?: ReactNode }) {
  return (
    <div className="rounded-xl border border-dashed border-slate-800 bg-navy-900/50 p-10 text-center">
      <p className="text-base font-medium text-slate-200">{title}</p>
      <p className="mt-1 text-sm text-slate-400">{subtitle}</p>
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}
