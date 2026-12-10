import asyncio
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from app.db.session import async_session_maker, engine
from app.models.ticket import Customer, Ticket, TicketMessage, TicketPriority, TicketStatus


async def seed():
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)
        await conn.run_sync(SQLModel.metadata.create_all)

    async with async_session_maker() as session:
        # Customers
        alice = Customer(
            id=uuid4(),
            name="Alice Johnson",
            email="alice@example.com",
            plan="pro",
            notes="Long-time customer, high volume",
        )
        bob = Customer(
            id=uuid4(),
            name="Bob Smith",
            email="bob@example.com",
            plan="free",
        )
        session.add(alice)
        session.add(bob)
        await session.commit()

        # Tickets
        t1 = Ticket(
            id=uuid4(),
            customer_id=alice.id,
            subject="Cannot access billing portal",
            status=TicketStatus.open,
            priority=TicketPriority.high,
            category="billing",
            created_at=datetime.now(timezone.utc) - timedelta(hours=3),
        )
        t2 = Ticket(
            id=uuid4(),
            customer_id=bob.id,
            subject="How do I reset my password?",
            status=TicketStatus.open,
            priority=TicketPriority.medium,
            category="account",
            created_at=datetime.now(timezone.utc) - timedelta(hours=1),
        )
        session.add(t1)
        session.add(t2)
        await session.commit()

        # Messages
        session.add_all([
            TicketMessage(
                ticket_id=t1.id,
                sender="customer",
                body="Hi, I keep getting a 403 when I try to open the billing page. Can you help?",
            ),
            TicketMessage(
                ticket_id=t2.id,
                sender="customer",
                body="I forgot my password and the reset email never arrives.",
            ),
        ])
        await session.commit()

        print("Seeded successfully")


if __name__ == "__main__":
    asyncio.run(seed())