from typing import Annotated, Optional
from typing_extensions import TypedDict

from langgraph.graph.message import add_messages

class ClassificationResult(TypedDict):
    category: str
    priority: str
    confidence: float
    reasoning_summary: str


class RetrievedEvidence(TypedDict):
    chunk_id: str
    content: str
    score: float
    article_title: str
    category: str
    source: str


class DraftResponse(TypedDict):
    body: str
    confidence: float
    used_sources: list[str]


class CheckResultState(TypedDict):
    ok: bool
    confidence: float
    issues: list[str]
    requires_human_review: bool
    summary: str


class CopilotState(TypedDict):
    ticket_id: str
    ticket: Optional[dict]
    customer: Optional[dict]
    classification: Optional[ClassificationResult]
    evidence: list[RetrievedEvidence]
    draft: Optional[DraftResponse]
    check: Optional[CheckResultState]
    error: Optional[str]
    # Optional: Keep for now, determine later whether this is useful
    messages: Annotated[list, add_messages]