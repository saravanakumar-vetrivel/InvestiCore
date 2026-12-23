import { useState, type FormEvent } from "react";
import { Button } from "../ui/Button";
import { Input } from "../ui/Input";

export function CaseForm({ onSubmit }: { onSubmit: (title: string, description: string) => Promise<void> }) {
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (title.trim().length < 3 || description.trim().length < 10) {
      setError("Title (min 3 chars) and description (min 10 chars) are required.");
      return;
    }
    setSubmitting(true);
    setError(null);
    try {
      await onSubmit(title.trim(), description.trim());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create case");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {error && <p className="rounded-lg bg-red-500/10 p-3 text-sm text-red-400">{error}</p>}
      <div>
        <label className="mb-1 block text-xs font-medium text-slate-300">Case Title</label>
        <Input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="e.g., The Missing Diamond" required />
      </div>
      <div>
        <label className="mb-1 block text-xs font-medium text-slate-300">Case Description</label>
        <textarea value={description} onChange={(e) => setDescription(e.target.value)} rows={4} placeholder="Describe the fictional incident..." className="w-full rounded-lg border border-slate-700 bg-navy-950 px-3 py-2 text-sm text-slate-100 placeholder-slate-500 focus:border-cyan-500 focus:outline-none" required />
      </div>
      <div className="flex justify-end"><Button type="submit" disabled={submitting}>{submitting ? "Creating..." : "Create Case"}</Button></div>
    </form>
  );
}
