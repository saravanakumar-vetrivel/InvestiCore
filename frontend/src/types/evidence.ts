export type EvidenceType =
  | "witness_statement"
  | "cctv_report"
  | "police_report"
  | "forensic_report"
  | "video_recording"
  | "voice_recording"
  | "observation"
  | "other";

export interface EvidenceItem {
  id: string;
  case_id: string;
  evidence_type: EvidenceType;
  source_label: string;
  content: string;
  observed_at: string | null;
  media_key?: string | null;
  media_url?: string | null;
  media_content_type?: string | null;
  media_filename?: string | null;
  media_size_bytes?: number | null;
  created_at: string;
}

export interface CreateEvidencePayload {
  evidence_type: EvidenceType;
  source_label: string;
  content: string;
  observed_at?: string | null;
  file?: File | null;
}
