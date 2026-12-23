export interface ExtractedFact {
  fact: string;
  evidence_ids: string[];
  timestamp?: string | null;
  entities?: string[];
}

export interface TimelineEvent {
  timestamp: string | null;
  event: string;
  evidence_ids: string[];
  is_undated?: boolean;
}

export interface ContradictionItem {
  description: string;
  evidence_ids: string[];
  explanation: string;
  possible_benign_explanation?: boolean;
}

export interface HypothesisItem {
  explanation: string;
  supporting_evidence: string[];
  contradicting_evidence: string[];
  missing_information: string[];
  confidence: "low" | "medium" | "high";
}

export interface InvestigationReport {
  summary: string;
  facts: ExtractedFact[];
  timeline: TimelineEvent[];
  contradictions: ContradictionItem[];
  hypotheses: HypothesisItem[];
  follow_up_questions: string[];
  limitations: string[];
}

export interface AnalysisRun {
  id: string;
  case_id: string;
  status: "queued" | "processing" | "completed" | "failed";
  model_name?: string;
  result: InvestigationReport | null;
  error_message: string | null;
  created_at?: string;
  completed_at?: string | null;
}

export interface AnalysisStatusResponse {
  analysis_id: string;
  status: "queued" | "processing" | "completed" | "failed";
  error_message?: string | null;
}
