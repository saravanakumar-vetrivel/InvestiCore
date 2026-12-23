import { useCallback, useEffect, useState } from "react";
import { getAnalysis, getAnalysisStatus, getLatestCaseAnalysis } from "../api/analysis";
import { extractErrorMessage } from "../api/client";
import type { AnalysisRun } from "../types/analysis";

export function useAnalysis(caseId: string) {
  const [analysis, setAnalysis] = useState<AnalysisRun | null>(null);
  const [activeId, setActiveId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadLatest = useCallback(async () => {
    const latest = await getLatestCaseAnalysis(caseId);
    if (latest) {
      setAnalysis(latest);
      if (latest.status === "queued" || latest.status === "processing") {
        setActiveId(latest.id);
      }
    }
  }, [caseId]);

  useEffect(() => { loadLatest(); }, [loadLatest]);

  const startTracking = useCallback((analysisId: string) => {
    setError(null);
    setAnalysis({
      id: analysisId,
      case_id: caseId,
      status: "queued",
      result: null,
      error_message: null,
    });
    setActiveId(analysisId);
  }, [caseId]);

  useEffect(() => {
    if (!activeId) return;
    let cancelled = false;

    const poll = async () => {
      try {
        const st = await getAnalysisStatus(activeId);
        if (cancelled) return;
        setAnalysis((prev) =>
          prev
            ? { ...prev, status: st.status, error_message: st.error_message ?? prev.error_message }
            : { id: activeId, case_id: caseId, status: st.status, result: null, error_message: st.error_message ?? null }
        );
        if (st.status === "completed" || st.status === "failed") {
          const full = await getAnalysis(activeId);
          if (!cancelled) {
            setAnalysis(full);
            setActiveId(null);
          }
        }
      } catch (err) {
        if (!cancelled) setError(extractErrorMessage(err));
      }
    };

    poll();
    const timer = setInterval(poll, 2500);
    return () => {
      cancelled = true;
      clearInterval(timer);
    };
  }, [activeId, caseId]);

  return { analysis, error, startTracking, reload: loadLatest };
}
