export type CaseStatus = "open" | "archived";
export type AnalysisStatusType = "not_started" | "queued" | "processing" | "completed" | "failed";

export interface CaseItem {
  id: string;
  title: string;
  description: string;
  status: CaseStatus;
  analysis_status: AnalysisStatusType;
  created_at: string;
  updated_at: string;
  evidence_count: number;
}

export interface CaseListResponse {
  items: CaseItem[];
  total: number;
  page: number;
  page_size: number;
}

export interface CreateCasePayload {
  title: string;
  description: string;
}

export interface AnalyzeCaseResponse {
  analysis_id: string;
  status: "queued";
}
