from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import selectinload
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.db.session import get_session
from app.models.schemas import TicketListItem, TicketDto
from app.models.ticket import Ticket, TicketStatus

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.get("", response_model=list[TicketListItem])
async def list_tickets(
    status: Optional[TicketStatus] = None,
    limit: int = Query(50, le=100),
    session: AsyncSession = Depends(get_session),
):
    query = select(Ticket).options(selectinload(Ticket.customer))
    if status:
        query = query.where(Ticket.status == status)
    query = query.order_by(Ticket.created_at.desc()).limit(limit)

    result = await session.exec(query)
    tickets = result.all()

    return [
        TicketListItem(
            id=t.id,
            subject=t.subject,
            status=t.status,
            priority=t.priority,
            category=t.category,
            created_at=t.created_at,
            customer_name=t.customer.name if t.customer else None,
        )
        for t in tickets
    ]


@router.get("/{ticket_id}", response_model=TicketDto)
async def get_ticket(
    ticket_id: UUID,
    session: AsyncSession = Depends(get_session),
):
    query = (
        select(Ticket)
        .where(Ticket.id == ticket_id)
        .options(
            selectinload(Ticket.customer),
            selectinload(Ticket.messages),
        )
    )
    result = await session.exec(query)
    ticket = result.first()

    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    return ticket