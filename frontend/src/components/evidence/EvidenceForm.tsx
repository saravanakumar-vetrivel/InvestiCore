import { useState, type FormEvent } from "react";
import { Upload } from "lucide-react";
import type { CreateEvidencePayload, EvidenceType } from "../../types/evidence";
import { Button } from "../ui/Button";
import { Input } from "../ui/Input";

export function EvidenceForm({ onSubmit }: { onSubmit: (p: CreateEvidencePayload) => Promise<void> }) {
  const [evidenceType, setEvidenceType] = useState<EvidenceType>("witness_statement");
  const [sourceLabel, setSourceLabel] = useState("");
  const [content, setContent] = useState("");
  const [observedAt, setObservedAt] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      await onSubmit({
        evidence_type: evidenceType,
        source_label: sourceLabel.trim(),
        content: content.trim(),
        observed_at: observedAt ? new Date(observedAt).toISOString() : null,
        file,
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save evidence");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {error && <p className="rounded-lg bg-red-500/10 p-3 text-sm text-red-400">{error}</p>}
      <div>
        <label className="mb-1 block text-xs font-medium text-slate-300">Evidence Type New</label>
        <select value={evidenceType} onChange={(e) => setEvidenceType(e.target.value as EvidenceType)} className="w-full rounded-lg border border-slate-700 bg-navy-950 px-3 py-2 text-sm text-slate-100">
          <option value="witness_statement">Witness Statement</option>
          <option value="cctv_report">CCTV Report</option>
          <option value="video_recording">Video Evidence (S3 / Local)</option>
          <option value="voice_recording">Voice Recording (S3 / Local)</option>
          <option value="police_report">Police / Security Report</option>
          <option value="forensic_report">Forensic Report</option>
          <option value="observation">Observation</option>
          <option value="other">Other</option>
        </select>
      </div>
      <div>
        <label className="mb-1 block text-xs font-medium text-slate-300">Source Label</label>
        <Input value={sourceLabel} onChange={(e) => setSourceLabel(e.target.value)} placeholder="e.g., Witness A / Corridor Camera 3B" required />
      </div>
      <div>
        <label className="mb-1 block text-xs font-medium text-slate-300">Content / Transcript Summary</label>
        <textarea value={content} onChange={(e) => setContent(e.target.value)} rows={3} className="w-full rounded-lg border border-slate-700 bg-navy-950 px-3 py-2 text-sm text-slate-100" placeholder="Statement text, CCTV log, or audio/video notes..." required />
      </div>
      <div>
        <label className="mb-1 block text-xs font-medium text-slate-300">Video or Voice Recording (Optional, max 100MB)</label>
        <label className="flex cursor-pointer items-center gap-2 rounded-lg border border-dashed border-slate-700 bg-navy-950 px-3 py-2.5 text-xs text-slate-300 hover:border-cyan-500">
          <Upload className="h-4 w-4 text-cyan-400" />
          <span>{file ? `${file.name} (${(file.size / 1024 / 1024).toFixed(2)} MB)` : "Attach MP4, WebM, MP3, WAV, M4A..."}</span>
          <input type="file" accept="video/*,audio/*" className="hidden" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
        </label>
      </div>
      <div>
        <label className="mb-1 block text-xs font-medium text-slate-300">Observed At (optional)</label>
        <Input type="datetime-local" value={observedAt} onChange={(e) => setObservedAt(e.target.value)} />
      </div>
      <div className="flex justify-end">
        <Button type="submit" disabled={submitting}>{submitting ? "Uploading..." : "Add Evidence"}</Button>
      </div>
    </form>
  );
}
