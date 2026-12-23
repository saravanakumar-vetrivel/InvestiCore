import { Loader2 } from "lucide-react";
export function Loader({ label = "Loading..." }: { label?: string }) {
  return (
    <div className="flex items-center justify-center gap-2 py-8 text-slate-400">
      <Loader2 className="h-5 w-5 animate-spin text-cyan-400" />
      <span className="text-sm">{label}</span>
    </div>
  );
}
