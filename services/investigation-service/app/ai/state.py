from typing import Any, TypedDict


class InvestigationState(TypedDict, total=False):
    case_id: str
    case_title: str
    case_description: str
    evidence: list[dict[str, Any]]
    valid_evidence_ids: list[str]
    summary: str
    facts: list[dict[str, Any]]
    timeline: list[dict[str, Any]]
    contradictions: list[dict[str, Any]]
    hypotheses: list[dict[str, Any]]
    follow_up_questions: list[str]
    limitations: list[str]
    final_report: dict[str, Any]
