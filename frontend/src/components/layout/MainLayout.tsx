import type { ReactNode } from "react";
import { Sidebar } from "./Sidebar";
export function MainLayout({ children }: { children: ReactNode }) {
  return (
    <div className="flex min-h-screen bg-navy-950 text-slate-100">
      <Sidebar />
      <main className="flex-1 overflow-y-auto">{children}</main>
    </div>
  );
}
