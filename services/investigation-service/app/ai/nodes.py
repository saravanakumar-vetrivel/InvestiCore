import asyncio
import json
import logging
import time
from langchain_core.messages import HumanMessage, SystemMessage
from app.ai.prompts import (
    BUILD_TIMELINE_PROMPT,
    DETECT_CONTRADICTIONS_PROMPT,
    EXTRACT_FACTS_PROMPT,
    GENERATE_HYPOTHESES_PROMPT,
    GENERATE_QUESTIONS_PROMPT,
    SAFETY_SYSTEM_PREAMBLE,
)
from app.ai.schemas import (
    ContradictionOutput,
    FactExtractionOutput,
    FinalInvestigationReport,
    HypothesisOutput,
    QuestionsOutput,
    TimelineOutput,
    validate_report_references,
)
from app.ai.state import InvestigationState

logger = logging.getLogger(__name__)


def make_nodes(llm, node_timeout: int = 45):
    async def _invoke_structured(schema, prompt: str, data: dict | list, node_name: str):
        t0 = time.monotonic()
        logger.info("LangGraph node=%s started", node_name)
        structured = llm.with_structured_output(schema)
        result = await asyncio.wait_for(
            structured.ainvoke(
                [
                    SystemMessage(content=SAFETY_SYSTEM_PREAMBLE),
                    HumanMessage(content=f"{prompt}\n\nDATA:\n{json.dumps(data)}"),
                ]
            ),
            timeout=node_timeout,
        )
        logger.info("LangGraph node=%s completed in %.2fs", node_name, time.monotonic() - t0)
        return result

    async def extract_facts(state: InvestigationState) -> InvestigationState:
        result: FactExtractionOutput = await _invoke_structured(
            FactExtractionOutput,
            EXTRACT_FACTS_PROMPT,
            {
                "case_title": state["case_title"],
                "case_description": state["case_description"],
                "evidence": state["evidence"],
            },
            "extract_facts",
        )
        return {
            "summary": result.summary,
            "facts": [f.model_dump() for f in result.facts],
        }

    async def build_timeline(state: InvestigationState) -> InvestigationState:
        result: TimelineOutput = await _invoke_structured(
            TimelineOutput,
            BUILD_TIMELINE_PROMPT,
            state.get("facts", []),
            "build_timeline",
        )
        return {"timeline": [t.model_dump() for t in result.timeline]}

    async def detect_contradictions(state: InvestigationState) -> InvestigationState:
        result: ContradictionOutput = await _invoke_structured(
            ContradictionOutput,
            DETECT_CONTRADICTIONS_PROMPT,
            {"facts": state.get("facts", []), "evidence": state["evidence"]},
            "detect_contradictions",
        )
        return {"contradictions": [c.model_dump() for c in result.contradictions]}

    async def generate_hypotheses(state: InvestigationState) -> InvestigationState:
        result: HypothesisOutput = await _invoke_structured(
            HypothesisOutput,
            GENERATE_HYPOTHESES_PROMPT,
            {
                "facts": state.get("facts", []),
                "timeline": state.get("timeline", []),
                "contradictions": state.get("contradictions", []),
            },
            "generate_hypotheses",
        )
        return {"hypotheses": [h.model_dump() for h in result.hypotheses]}

    async def generate_questions(state: InvestigationState) -> InvestigationState:
        result: QuestionsOutput = await _invoke_structured(
            QuestionsOutput,
            GENERATE_QUESTIONS_PROMPT,
            {
                "summary": state.get("summary", ""),
                "facts": state.get("facts", []),
                "timeline": state.get("timeline", []),
                "contradictions": state.get("contradictions", []),
                "hypotheses": state.get("hypotheses", []),
            },
            "generate_questions",
        )
        raw_report = FinalInvestigationReport(
            summary=state.get("summary", ""),
            facts=state.get("facts", []),
            timeline=state.get("timeline", []),
            contradictions=state.get("contradictions", []),
            hypotheses=state.get("hypotheses", []),
            follow_up_questions=result.follow_up_questions,
            limitations=result.limitations,
        )
        validated = validate_report_references(
            raw_report, set(state.get("valid_evidence_ids", []))
        )
        return {
            "follow_up_questions": validated.follow_up_questions,
            "limitations": validated.limitations,
            "final_report": validated.model_dump(),
        }

    return {
        "extract_facts": extract_facts,
        "build_timeline": build_timeline,
        "detect_contradictions": detect_contradictions,
        "generate_hypotheses": generate_hypotheses,
        "generate_questions": generate_questions,
    }
