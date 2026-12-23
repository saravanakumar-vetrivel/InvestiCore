import { Link, useLocation } from "react-router-dom";
import { FolderSearch, LayoutDashboard, ShieldAlert } from "lucide-react";

export function Sidebar() {
  const { pathname } = useLocation();
  return (
    <aside className="hidden w-64 flex-col border-r border-slate-800 bg-navy-900 p-5 md:flex">
      <Link to="/" className="flex items-center gap-2.5 text-white">
        <div className="rounded-lg bg-violet-600/20 p-2 text-violet-400"><FolderSearch className="h-6 w-6" /></div>
        <div>
          <span className="text-lg font-bold tracking-tight">MysteryAI</span>
          <p className="text-[11px] text-slate-400">Forensic Intelligence</p>
        </div>
      </Link>
      <nav className="mt-8 flex flex-col gap-1.5">
        <Link to="/" className={`flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium ${pathname === "/" ? "bg-violet-600/20 text-violet-300" : "text-slate-400 hover:bg-navy-800 hover:text-white"}`}>
          <LayoutDashboard className="h-4 w-4" /> Dashboard
        </Link>
      </nav>
      <div className="mt-auto rounded-lg border border-slate-800 bg-navy-950 p-3 text-xs text-slate-400">
        <div className="flex items-center gap-1.5 font-medium text-amber-400"><ShieldAlert className="h-4 w-4" /> Fictional Investigation Only</div>
        <p className="mt-1 leading-relaxed">AI outputs distinguish source-supported facts from unverified hypotheses and never infer guilt.</p>
      </div>
    </aside>
  );
}
