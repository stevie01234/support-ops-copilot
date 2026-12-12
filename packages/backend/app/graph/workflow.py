from langgraph.graph import StateGraph, START, END

from app.graph.state import CopilotState
from app.graph.nodes import load_ticket, classify, retrieve, draft, check


def build_copilot_graph():
    graph = StateGraph(CopilotState)

    graph.add_node("load_ticket", load_ticket)
    graph.add_node("classify", classify)
    graph.add_node("retrieve", retrieve)
    graph.add_node("draft", draft)
    graph.add_node("check", check)

    graph.add_edge(START, "load_ticket")
    graph.add_edge("load_ticket", "classify")
    graph.add_edge("classify", "retrieve")
    graph.add_edge("retrieve", "draft")
    graph.add_edge("draft", "check")
    graph.add_edge("check", END)

    return graph.compile()


# Singleton for the app
copilot_graph = build_copilot_graph()