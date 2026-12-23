import { useCallback, useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { ArrowLeft, Plus, Sparkles } from "lucide-react";
import { addEvidence, getCase, getEvidence, requestAnalysis } from "../api/cases";
import { extractErrorMessage } from "../api/client";
import { useAnalysis } from "../hooks/useAnalysis";
import type { CaseItem } from "../types/case";
import type { CreateEvidencePayload, EvidenceItem } from "../types/evidence";
import { Header } from "../components/layout/Header";
import { EvidenceList } from "../components/evidence/EvidenceList";
import { EvidenceForm } from "../components/evidence/EvidenceForm";
import { AnalysisStatus } from "../components/analysis/AnalysisStatus";
import { AnalysisResults } from "../components/analysis/AnalysisResults";
import { Button } from "../components/ui/Button";
import { Modal } from "../components/ui/Modal";
import { Loader } from "../components/ui/Loader";
import { EmptyState } from "../components/ui/EmptyState";

export function CaseDetails() {
  const { caseId = "" } = useParams();
  const [caseData, setCaseData] = useState<CaseItem | null>(null);
  const [evidence, setEvidence] = useState<EvidenceItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [evModal, setEvModal] = useState(false);
  const [triggering, setTriggering] = useState(false);

  const { analysis, startTracking } = useAnalysis(caseId);

  const loadData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [c, ev] = await Promise.all([getCase(caseId), getEvidence(caseId)]);
      setCaseData(c);
      setEvidence(ev);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [caseId]);

  useEffect(() => { loadData(); }, [loadData]);

  async function handleAddEvidence(payload: CreateEvidencePayload) {
    await addEvidence(caseId, payload);
    setEvModal(false);
    await loadData();
  }

  async function handleAnalyze() {
    setTriggering(true);
    setError(null);
    try {
      const res = await requestAnalysis(caseId);
      startTracking(res.analysis_id);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setTriggering(false);
    }
  }

  if (loading) return <Loader label="Loading case workspace..." />;
  if (!caseData) return <div className="p-6 text-red-400">{error || "Case not found"}</div>;

  const isRunning = analysis?.status === "queued" || analysis?.status === "processing";

  return (
    <div>
      <Header title={caseData.title} subtitle={caseData.description} />
      <div className="space-y-6 p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <Link to="/" className="inline-flex items-center gap-1.5 text-sm text-slate-400 hover:text-white">
            <ArrowLeft className="h-4 w-4" /> Back to Dashboard
          </Link>
          <div className="flex gap-2">
            <Button variant="secondary" onClick={() => setEvModal(true)}><Plus className="h-4 w-4" /> Add Evidence</Button>
            <Button onClick={handleAnalyze} disabled={triggering || isRunning || evidence.length === 0}>
              <Sparkles className="h-4 w-4" /> {isRunning ? "Analyzing..." : "Analyze Case"}
            </Button>
          </div>
        </div>

        {error && <p className="rounded-lg bg-red-500/10 p-3 text-sm text-red-400">{error}</p>}

        <section className="space-y-3">
          <h2 className="text-base font-semibold text-white">Evidence ({evidence.length})</h2>
          {evidence.length === 0 ? (
            <EmptyState title="No evidence recorded" subtitle="Add witness statements, video/voice recordings, or CCTV reports before running AI analysis." action={<Button variant="secondary" onClick={() => setEvModal(true)}>Add Evidence</Button>} />
          ) : <EvidenceList items={evidence} />}
        </section>

        {analysis && (
          <section className="space-y-4">
            <h2 className="text-base font-semibold text-white">AI Investigation Report</h2>
            <AnalysisStatus status={analysis.status} error={analysis.error_message} />
            {analysis.status === "completed" && analysis.result && <AnalysisResults report={analysis.result} />}
          </section>
        )}
      </div>

      <Modal open={evModal} title="Add Evidence Item" onClose={() => setEvModal(false)}>
        <EvidenceForm onSubmit={handleAddEvidence} />
      </Modal>
    </div>
  );
}
