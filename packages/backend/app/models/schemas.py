from datetime import datetime
from typing import Optional, Literal
from uuid import UUID

from pydantic import BaseModel

from app.models.ticket import TicketPriority, TicketStatus

class CustomerDto(BaseModel):
    id: UUID
    name: str
    email: str
    plan: str
    account_status: str
    notes: Optional[str] = None

class TicketMessageDto(BaseModel):
    id: UUID
    sender: str
    body:str
    created_at: datetime

class TicketDto(BaseModel):
    id: UUID
    subject: str
    status: TicketStatus
    priority: TicketPriority
    category: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    customer: Optional[CustomerDto]
    messages: list[TicketMessageDto]

class TicketListItem(BaseModel):
    id: UUID
    subject: str
    status: TicketStatus
    priority: TicketPriority
    category: Optional[str] = None
    created_at: datetime
    customer_name: Optional[str] = None

class SearchResultDto(BaseModel):
    chunk_id: UUID
    content: str
    score: float
    article_id: UUID
    article_title: str
    category: str
    source: str

class StartRunRequestDto(BaseModel):
    ticket_id: UUID

class StartRunResponseDto(BaseModel):
    run_id: str
    status: str
    classification: dict | None = None
    evidence: list[dict] = []
    draft: dict | None = None
    check: dict | None = None

class ReviewRequestDto(BaseModel):
    action: Literal["approve", "edit", "reject"]
    edited_body: str | None = None
    note: str | None = None

class ReviewResponseDto(BaseModel):
    run_id: str
    status: str
    final_reply: str | None = None