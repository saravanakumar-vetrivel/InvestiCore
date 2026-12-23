import pytest
from app.ai.graph import build_investigation_graph
from app.ai.schemas import (
    ContradictionItem,
    ContradictionOutput,
    ExtractedFact,
    FactExtractionOutput,
    HypothesisItem,
    HypothesisOutput,
    QuestionsOutput,
    TimelineEvent,
    TimelineOutput,
)


class FakeStructuredLLM:
    def __init__(self, schema):
        self.schema = schema

    async def ainvoke(self, messages):
        if self.schema is FactExtractionOutput:
            return FactExtractionOutput(
                summary="A diamond disappeared from room 302.",
                facts=[ExtractedFact(fact="Worker seen at 8:30 PM.", evidence_ids=["ev-1", "bad-id"])],
            )
        if self.schema is TimelineOutput:
            return TimelineOutput(timeline=[TimelineEvent(timestamp="2026-11-20T20:30:00Z", event="Worker seen.", evidence_ids=["ev-1"])])
        if self.schema is ContradictionOutput:
            return ContradictionOutput(contradictions=[ContradictionItem(description="Timing gap", evidence_ids=["ev-1"], explanation="Benign")])
        if self.schema is HypothesisOutput:
            return HypothesisOutput(hypotheses=[HypothesisItem(explanation="Entered at 8:42", supporting_evidence=["ev-1"], confidence="low")])
        return QuestionsOutput(follow_up_questions=["Check keycard logs?"], limitations=["No video"])


class FakeLLM:
    def with_structured_output(self, schema):
        return FakeStructuredLLM(schema)


@pytest.mark.asyncio
async def test_parallel_langgraph_strips_hallucinated_ids():
    graph = build_investigation_graph(FakeLLM())
    result = await graph.ainvoke(
        {
            "case_id": "case-1",
            "case_title": "The Missing Diamond",
            "case_description": "A diamond disappeared.",
            "evidence": [{"id": "ev-1", "type": "witness_statement", "source": "A", "content": "Saw worker."}],
            "valid_evidence_ids": ["ev-1"],
        }
    )
    assert result["final_report"]["facts"][0]["evidence_ids"] == ["ev-1"]
