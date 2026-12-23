import { AlertCircle, CheckCircle2, Clock, Loader2 } from "lucide-react";

export function AnalysisStatus({ status, error }: { status: string; error?: string | null }) {
  if (status === "queued" || status === "processing") {
    return (
      <div className="flex items-center gap-3 rounded-xl border border-cyan-500/30 bg-cyan-500/10 p-4 text-cyan-200">
        {status === "queued" ? <Clock className="h-5 w-5" /> : <Loader2 className="h-5 w-5 animate-spin" />}
        <div>
          <p className="text-sm font-semibold capitalize">Analysis {status}</p>
          <p className="text-xs text-cyan-300/80">LangGraph + Gemini pipeline is analyzing supplied evidence...</p>
        </div>
      </div>
    );
  }
  if (status === "failed") {
    return (
      <div className="flex items-center gap-3 rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-red-200">
        <AlertCircle className="h-5 w-5" />
        <div>
          <p className="text-sm font-semibold">Analysis Failed</p>
          <p className="text-xs text-red-300/80">{error || "An error occurred during AI processing."}</p>
        </div>
      </div>
    );
  }
  return (
    <div className="flex items-center gap-3 rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-4 text-emerald-200">
      <CheckCircle2 className="h-5 w-5" />
      <p className="text-sm font-semibold">Analysis Completed</p>
    </div>
  );
}
