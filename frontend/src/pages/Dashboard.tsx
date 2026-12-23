import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Plus } from "lucide-react";
import { createCase } from "../api/cases";
import { useCases } from "../hooks/useCases";
import { Header } from "../components/layout/Header";
import { CaseList } from "../components/cases/CaseList";
import { CaseForm } from "../components/cases/CaseForm";
import { Button } from "../components/ui/Button";
import { Modal } from "../components/ui/Modal";
import { Loader } from "../components/ui/Loader";
import { EmptyState } from "../components/ui/EmptyState";

export function Dashboard() {
  const { cases, loading, error } = useCases();
  const [modalOpen, setModalOpen] = useState(false);
  const navigate = useNavigate();

  const openCases = cases.filter((c) => c.status === "open").length;
  const completed = cases.filter((c) => c.analysis_status === "completed").length;
  const pending = cases.filter((c) => c.analysis_status === "queued" || c.analysis_status === "processing").length;

  async function handleCreate(title: string, description: string) {
    const created = await createCase({ title, description });
    setModalOpen(false);
    navigate(`/cases/${created.id}`);
  }

  return (
    <div>
      <Header title="Investigation Dashboard" subtitle="Manage fictional cases, upload video/voice evidence, and run AI-assisted analysis." />
      <div className="space-y-6 p-6">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[
            { label: "Total Cases", value: cases.length },
            { label: "Open Cases", value: openCases },
            { label: "Completed Analyses", value: completed },
            { label: "Pending Analyses", value: pending },
          ].map((stat) => (
            <div key={stat.label} className="rounded-xl border border-slate-800 bg-navy-900 p-4">
              <p className="text-xs text-slate-400">{stat.label}</p>
              <p className="mt-1 text-2xl font-bold text-white">{stat.value}</p>
            </div>
          ))}
        </div>

        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold text-white">Recent Investigation Cases</h2>
          <Button onClick={() => setModalOpen(true)}><Plus className="h-4 w-4" /> Create New Case</Button>
        </div>

        {error && <p className="rounded-lg bg-red-500/10 p-3 text-sm text-red-400">{error}</p>}
        {loading ? <Loader label="Loading cases..." /> : cases.length === 0 ? (
          <EmptyState title="No investigation cases yet" subtitle="Create your first fictional case to begin adding evidence." action={<Button onClick={() => setModalOpen(true)}>Create Case</Button>} />
        ) : <CaseList items={cases} />}
      </div>

      <Modal open={modalOpen} title="Create Investigation Case" onClose={() => setModalOpen(false)}>
        <CaseForm onSubmit={handleCreate} />
      </Modal>
    </div>
  );
}
