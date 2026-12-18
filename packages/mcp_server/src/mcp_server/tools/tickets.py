from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

async def fetch_ticket(session: AsyncSession, ticket_id: str) -> dict:
    tid = UUID(ticket_id)

    ticket_statement = text(
        """
        SELECT
            t.id,
            t.subject,
            t.status::text AS status,
            t.priority::text AS priority,
            t.category,
            t.created_at,
            t.updated_at,
            c.id AS customer_id,
            c.name AS customer_name,
            c.email AS customer_email,
            c.plan AS customer_plan,
            c.account_status AS customer_account_status,
            c.notes AS customer_notes
        FROM ticket t
        LEFT JOIN customer c ON c.id = t.customer_id
        WHERE t.id = :tid
        """
    )
    ticket_rows = await session.execute(ticket_statement, {"tid": tid})
    ticket = ticket_rows.mappings().first()
    if not ticket:
        raise ValueError(f"Ticket not found: {ticket_id}")

    message_statement = text(
        """
        SELECT id, sender, body, created_at
        FROM ticketmessage
        WHERE ticket_id = :tid
        ORDER BY created_at ASC
        """
    )
    message_rows = await session.execute(message_statement, {"tid": tid})
    messages = message_rows.mappings().all()

    return {
        "id": str(ticket["id"]),
        "subject": ticket["subject"],
        "status": ticket["status"],
        "priority": ticket["priority"],
        "category": ticket["category"],
        "created_at": ticket["created_at"].isoformat() if ticket["created_at"] else None,
        "updated_at": ticket["updated_at"].isoformat() if ticket["updated_at"] else None,
        "customer": {
            "id": str(ticket["customer_id"]) if ticket["customer_id"] else None,
            "name": ticket["customer_name"],
            "email": ticket["customer_email"],
            "plan": ticket["customer_plan"],
            "account_status": ticket["customer_account_status"],
            "notes": ticket["customer_notes"],
        } if ticket["customer_id"] else None,
        "messages": [
            {
                "id": str(m["id"]),
                "sender": m["sender"],
                "body": m["body"],
                "created_at": m["created_at"].isoformat() if m["created_at"] else None,
            }
            for m in messages
        ],
    }


async def add_ticket_message(
        session: AsyncSession,
        ticket_id: str,
        body: str,
        sender: str = "agent",
) -> dict:
    if not body or not body.strip():
        raise ValueError("Message body cannot be empty")

    if sender not in {"agent", "system"}:
        raise ValueError("Sender must be 'agent' or 'system'")

    tid = UUID(ticket_id)
    message_id = uuid4()
    created_at = datetime.now(timezone.utc)

    existing = await session.execute(
        text("SELECT id FROM ticket WHERE id = :tid"),
        {"tid": tid},
    )
    if not existing.first():
        raise ValueError(f"Ticket not found: {ticket_id}")

    await session.execute(
        text(
            """
            INSERT INTO ticketmessage (id, ticket_id, sender, body, created_at)
            VALUES (:id, :ticket_id, :sender, :body, :created_at)
            """
        ),
        {
            "id": message_id,
            "ticket_id": tid,
            "sender": sender,
            "body": body.strip(),
            "created_at": created_at,
        },
    )
    await session.commit()

    return {
        "id": str(message_id),
        "ticket_id": str(tid),
        "sender": sender,
        "body": body,
        "created_at": created_at.isoformat(),
    }
