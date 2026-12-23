from typing import Literal
from pydantic import BaseModel, Field


class ExtractedFact(BaseModel):
    fact: str = Field(..., description="Fact explicitly supported by evidence")
    evidence_ids: list[str] = Field(default_factory=list)
    timestamp: str | None = Field(default=None)
    entities: list[str] = Field(default_factory=list)


class FactExtractionOutput(BaseModel):
    summary: str = Field(..., description="Concise neutral overview of the case")
    facts: list[ExtractedFact] = Field(default_factory=list)


class TimelineEvent(BaseModel):
    timestamp: str | None = Field(default=None)
    event: str
    evidence_ids: list[str] = Field(default_factory=list)
    is_undated: bool = False


class TimelineOutput(BaseModel):
    timeline: list[TimelineEvent] = Field(default_factory=list)


class ContradictionItem(BaseModel):
    description: str
    evidence_ids: list[str] = Field(default_factory=list)
    explanation: str
    possible_benign_explanation: bool = True


class ContradictionOutput(BaseModel):
    contradictions: list[ContradictionItem] = Field(default_factory=list)


class HypothesisItem(BaseModel):
    explanation: str
    supporting_evidence: list[str] = Field(default_factory=list)
    contradicting_evidence: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    confidence: Literal["low", "medium", "high"] = "low"


class HypothesisOutput(BaseModel):
    hypotheses: list[HypothesisItem] = Field(default_factory=list)


class QuestionsOutput(BaseModel):
    follow_up_questions: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


class FinalInvestigationReport(BaseModel):
    summary: str
    facts: list[ExtractedFact]
    timeline: list[TimelineEvent]
    contradictions: list[ContradictionItem]
    hypotheses: list[HypothesisItem]
    follow_up_questions: list[str]
    limitations: list[str]


def filter_valid_evidence_ids(ids: list[str], valid_ids: set[str]) -> list[str]:
    seen: set[str] = set()
    cleaned: list[str] = []
    for eid in ids:
        if eid in valid_ids and eid not in seen:
            seen.add(eid)
            cleaned.append(eid)
    return cleaned


def validate_report_references(
    report: FinalInvestigationReport, valid_ids: set[str]
) -> FinalInvestigationReport:
    for fact in report.facts:
        fact.evidence_ids = filter_valid_evidence_ids(fact.evidence_ids, valid_ids)
    for event in report.timeline:
        event.evidence_ids = filter_valid_evidence_ids(event.evidence_ids, valid_ids)
        event.is_undated = event.timestamp is None or not str(event.timestamp).strip()
    for contradiction in report.contradictions:
        contradiction.evidence_ids = filter_valid_evidence_ids(contradiction.evidence_ids, valid_ids)
    for hyp in report.hypotheses:
        hyp.supporting_evidence = filter_valid_evidence_ids(hyp.supporting_evidence, valid_ids)
        hyp.contradicting_evidence = filter_valid_evidence_ids(hyp.contradicting_evidence, valid_ids)
    return report
