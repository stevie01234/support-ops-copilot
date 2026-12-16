from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from app.graph.state import CopilotState
from app.graph.nodes import (
    load_ticket, classify, retrieve, draft, check, wait_for_review, record_reply
)


def route_after_review(state: CopilotState) -> str:
    decision = state.get("review_decision") or {}
    action = decision.get("action")

    if action in {"approve", "edit"}:
        return "record_reply"
    
    return END


def build_copilot_graph(checkpointer: AsyncPostgresSaver):
    graph = StateGraph(CopilotState)

    graph.add_node("load_ticket", load_ticket)
    graph.add_node("classify", classify)
    graph.add_node("retrieve", retrieve)
    graph.add_node("draft", draft)
    graph.add_node("check", check)
    graph.add_node("wait_for_review", wait_for_review)
    graph.add_node("record_reply", record_reply)

    graph.add_edge(START, "load_ticket")
    graph.add_edge("load_ticket", "classify")
    graph.add_edge("classify", "retrieve")
    graph.add_edge("retrieve", "draft")
    graph.add_edge("draft", "check")
    graph.add_edge("check", "wait_for_review")
    graph.add_conditional_edges(
        "wait_for_review",
        route_after_review,
        {
            "record_reply": "record_reply",
            END: END
        },
    )
    graph.add_edge("record_reply", END)

    return graph.compile(checkpointer=checkpointer)