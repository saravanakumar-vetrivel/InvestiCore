import { apiClient } from "./client";
import type { AnalysisRun, AnalysisStatusResponse } from "../types/analysis";

export async function getAnalysis(analysisId: string): Promise<AnalysisRun> {
  const { data } = await apiClient.get<AnalysisRun>(`/api/analysis/${analysisId}`);
  return data;
}

export async function getAnalysisStatus(analysisId: string): Promise<AnalysisStatusResponse> {
  const { data } = await apiClient.get<AnalysisStatusResponse>(`/api/analysis/${analysisId}/status`);
  return data;
}

export async function getLatestCaseAnalysis(caseId: string): Promise<AnalysisRun | null> {
  try {
    const { data } = await apiClient.get<AnalysisRun>(`/api/analysis/case/${caseId}/latest`);
    return data;
  } catch {
    return null;
  }
}
