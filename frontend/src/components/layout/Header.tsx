export function Header({ title, subtitle }: { title: string; subtitle?: string }) {
  return (
    <header className="border-b border-slate-800 bg-navy-900/60 px-6 py-4">
      <h1 className="text-xl font-semibold text-white">{title}</h1>
      {subtitle && <p className="mt-0.5 text-sm text-slate-400">{subtitle}</p>}
    </header>
  );
}
