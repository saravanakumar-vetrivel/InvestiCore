import { apiClient } from "./client";
import type { AnalyzeCaseResponse, CaseItem, CaseListResponse, CreateCasePayload } from "../types/case";
import type { CreateEvidencePayload, EvidenceItem } from "../types/evidence";

export async function createCase(payload: CreateCasePayload): Promise<CaseItem> {
  const { data } = await apiClient.post<CaseItem>("/api/cases", payload);
  return data;
}

export async function listCases(page = 1, pageSize = 50): Promise<CaseListResponse> {
  const { data } = await apiClient.get<CaseListResponse>("/api/cases", {
    params: { page, page_size: pageSize },
  });
  return data;
}

export async function getCase(caseId: string): Promise<CaseItem> {
  const { data } = await apiClient.get<CaseItem>(`/api/cases/${caseId}`);
  return data;
}

export async function addEvidence(caseId: string, payload: CreateEvidencePayload): Promise<EvidenceItem> {
  if (payload.file) {
    const form = new FormData();
    form.append("evidence_type", payload.evidence_type);
    form.append("source_label", payload.source_label);
    form.append("content", payload.content);
    if (payload.observed_at) form.append("observed_at", payload.observed_at);
    form.append("file", payload.file);

    const { data } = await apiClient.post<EvidenceItem>(
      `/api/cases/${caseId}/evidence/upload`,
      form,
      { headers: { "Content-Type": "multipart/form-data" }, timeout: 120000 }
    );
    return data;
  }

  const { data } = await apiClient.post<EvidenceItem>(`/api/cases/${caseId}/evidence`, {
    evidence_type: payload.evidence_type,
    source_label: payload.source_label,
    content: payload.content,
    observed_at: payload.observed_at ?? null,
  });
  return data;
}

export async function getEvidence(caseId: string): Promise<EvidenceItem[]> {
  const { data } = await apiClient.get<EvidenceItem[]>(`/api/cases/${caseId}/evidence`);
  return data;
}

export async function requestAnalysis(caseId: string): Promise<AnalyzeCaseResponse> {
  const { data } = await apiClient.post<AnalyzeCaseResponse>(`/api/cases/${caseId}/analyze`);
  return data;
}
