from pydantic import BaseModel, Field
from typing import Literal


class TicketClassification(BaseModel):
    category: Literal[
        "billing",
        "account",
        "technical",
        "security",
        "how_to",
        "bug",
        "feature_request",
        "other",
    ] = Field(description="Primary category of the ticket")
    priority: Literal["low", "medium", "high", "urgent"] = Field(
        description="Suggested priority"
    )
    confidence: float = Field(
        ge=0.0, le=1.0, description="Confidence in the classification"
    )
    reasoning_summary: str = Field(
        description="Short 1-2 sentence explanation of the classification decision"
    )


class DraftResponse(BaseModel):
    body: str = Field(description="The suggested reply to the customer")
    confidence: float = Field(
        ge=0.0, le=1.0, description="Confidence that the reply is well-supported by the evidence"
    )
    used_sources: list[str] = Field(
        default_factory=list,
        description="Short references to the knowledge sources used (e.g. article titles)",
    )


class CheckResult(BaseModel):
    ok: bool = Field(description="Whether the draft is safe to present for human review")
    confidence: float = Field(
        ge=0.0, le=1.0, description="Overall confidence in the draft quality and grounding"
    )
    issues: list[str] = Field(
        default_factory=list,
        description="List of concrete problems found (empty if none)",
    )
    requires_human_review: bool = Field(
        description="True if a human should carefully review before sending"
    )
    summary: str = Field(
        description="Short 1-2 sentence assessment of the draft"
    )