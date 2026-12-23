from langgraph.graph import END, START, StateGraph
from app.ai.nodes import make_nodes
from app.ai.state import InvestigationState


def build_investigation_graph(llm, node_timeout: int = 45):
    nodes = make_nodes(llm, node_timeout=node_timeout)
    graph = StateGraph(InvestigationState)

    graph.add_node("extract_facts", nodes["extract_facts"])
    graph.add_node("build_timeline", nodes["build_timeline"])
    graph.add_node("detect_contradictions", nodes["detect_contradictions"])
    graph.add_node("generate_hypotheses", nodes["generate_hypotheses"])
    graph.add_node("generate_questions", nodes["generate_questions"])

    # Fan-out: build_timeline and detect_contradictions run in parallel after extract_facts
    graph.add_edge(START, "extract_facts")
    graph.add_edge("extract_facts", "build_timeline")
    graph.add_edge("extract_facts", "detect_contradictions")
    graph.add_edge(["build_timeline", "detect_contradictions"], "generate_hypotheses")
    graph.add_edge("generate_hypotheses", "generate_questions")
    graph.add_edge("generate_questions", END)

    return graph.compile()
