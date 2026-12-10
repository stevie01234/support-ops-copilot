import asyncio
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from app.db.session import engine
from app.models.ticket import (
    Customer,
    Ticket,
    TicketMessage,
    TicketPriority,
    TicketStatus,
)


def utcnow():
    return datetime.now(timezone.utc)


async def seed():
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)
        await conn.run_sync(SQLModel.metadata.create_all)

    async with AsyncSession(engine) as session:
        # ---------- Customers ----------
        alice = Customer(
            id=uuid4(),
            name="Alice Johnson",
            email="alice.johnson@example.com",
            plan="pro",
            account_status="active",
            notes="Long-time customer. High volume of support tickets historically.",
        )
        bob = Customer(
            id=uuid4(),
            name="Bob Smith",
            email="bob.smith@example.com",
            plan="free",
            account_status="active",
            notes=None,
        )
        carol = Customer(
            id=uuid4(),
            name="Carol Williams",
            email="carol.w@techcorp.io",
            plan="enterprise",
            account_status="active",
            notes="Enterprise account – escalate billing issues quickly.",
        )
        dave = Customer(
            id=uuid4(),
            name="Dave Okonkwo",
            email="dave.okonkwo@example.com",
            plan="pro",
            account_status="past_due",
            notes="Payment failed last month. Account restricted.",
        )
        erin = Customer(
            id=uuid4(),
            name="Erin Park",
            email="erin.park@example.com",
            plan="free",
            account_status="active",
            notes=None,
        )

        # Capture IDs while we still have them (before any expiration issues)
        alice_id = alice.id
        bob_id = bob.id
        carol_id = carol.id
        dave_id = dave.id
        erin_id = erin.id

        session.add_all([alice, bob, carol, dave, erin])
        await session.commit()

        # ---------- Tickets + Messages ----------
        now = utcnow()

        tickets_data = [
            {
                "customer_id": alice_id,
                "subject": "Cannot access billing portal",
                "status": TicketStatus.open,
                "priority": TicketPriority.high,
                "category": "billing",
                "created_at": now - timedelta(hours=4),
                "messages": [
                    (
                        "customer",
                        "Hi, I keep getting a 403 error when I try to open the billing page. "
                        "I need to update my payment method before the next invoice.",
                    ),
                ],
            },
            {
                "customer_id": bob_id,
                "subject": "Password reset email never arrives",
                "status": TicketStatus.open,
                "priority": TicketPriority.medium,
                "category": "account",
                "created_at": now - timedelta(hours=2),
                "messages": [
                    (
                        "customer",
                        "I forgot my password and clicked “Forgot password”, but the reset email never arrives. "
                        "I’ve checked spam and waited over an hour.",
                    ),
                ],
            },
            {
                "customer_id": carol_id,
                "subject": "Request: export audit logs as CSV",
                "status": TicketStatus.open,
                "priority": TicketPriority.low,
                "category": "feature_request",
                "created_at": now - timedelta(days=1, hours=3),
                "messages": [
                    (
                        "customer",
                        "For compliance we need to export the last 90 days of audit logs as CSV. "
                        "Is this possible today, or is it on the roadmap?",
                    ),
                ],
            },
            {
                "customer_id": alice_id,
                "subject": "API returning 429 too many requests",
                "status": TicketStatus.open,
                "priority": TicketPriority.high,
                "category": "technical",
                "created_at": now - timedelta(hours=6),
                "messages": [
                    (
                        "customer",
                        "Our integration started receiving 429 responses this morning around 09:40 UTC. "
                        "We’re well under the documented rate limits. Can you check if something changed?",
                    ),
                ],
            },
            {
                "customer_id": carol_id,
                "subject": "Unexpected charge on October invoice",
                "status": TicketStatus.open,
                "priority": TicketPriority.high,
                "category": "billing",
                "created_at": now - timedelta(hours=9),
                "messages": [
                    (
                        "customer",
                        "We were charged for 12 additional seats on the October invoice, but we only added 3. "
                        "Can you investigate and issue a correction?",
                    ),
                ],
            },
            {
                "customer_id": dave_id,
                "subject": "Account restricted – need to update payment",
                "status": TicketStatus.open,
                "priority": TicketPriority.urgent,
                "category": "billing",
                "created_at": now - timedelta(hours=1),
                "messages": [
                    (
                        "customer",
                        "I can’t log in anymore. The login page says my account is restricted. "
                        "I believe it’s because of a failed payment. How can I update my card and restore access?",
                    ),
                ],
            },
            {
                "customer_id": erin_id,
                "subject": "How do I add a second admin user?",
                "status": TicketStatus.open,
                "priority": TicketPriority.low,
                "category": "how_to",
                "created_at": now - timedelta(hours=5),
                "messages": [
                    (
                        "customer",
                        "I’d like to give my colleague admin access. I can’t find the option in the settings. "
                        "Is this only available on paid plans?",
                    ),
                ],
            },
            {
                "customer_id": bob_id,
                "subject": "Dashboard charts show incorrect numbers",
                "status": TicketStatus.open,
                "priority": TicketPriority.medium,
                "category": "bug",
                "created_at": now - timedelta(hours=7),
                "messages": [
                    (
                        "customer",
                        "The “Active Users” chart on the main dashboard is showing numbers that don’t match "
                        "the detailed user list. The chart is roughly 30% higher. Happening since yesterday.",
                    ),
                ],
            },
            {
                "customer_id": alice_id,
                "subject": "Need help with SSO and also a billing question",
                "status": TicketStatus.open,
                "priority": TicketPriority.medium,
                "category": None,
                "created_at": now - timedelta(hours=3),
                "messages": [
                    (
                        "customer",
                        "We’re trying to set up SAML SSO and keep getting an error about the ACS URL. "
                        "Also, while I have you – will enabling SSO change our per-seat pricing?",
                    ),
                ],
            },
            {
                "customer_id": carol_id,
                "subject": "Suspicious login attempt notifications",
                "status": TicketStatus.open,
                "priority": TicketPriority.high,
                "category": "security",
                "created_at": now - timedelta(hours=2, minutes=30),
                "messages": [
                    (
                        "customer",
                        "Several team members received “new login from unknown device” emails in the last hour. "
                        "None of them recognize the locations (IPs in Eastern Europe). Should we force a password reset?",
                    ),
                ],
            },
        ]

        for t in tickets_data:
            ticket = Ticket(
                id=uuid4(),
                customer_id=t["customer_id"],
                subject=t["subject"],
                status=t["status"],
                priority=t["priority"],
                category=t["category"],
                created_at=t["created_at"],
                updated_at=t["created_at"],
            )
            session.add(ticket)
            await session.flush()

            for i, (sender, body) in enumerate(t["messages"]):
                msg = TicketMessage(
                    id=uuid4(),
                    ticket_id=ticket.id,
                    sender=sender,
                    body=body,
                    created_at=t["created_at"] + timedelta(minutes=i * 2),
                )
                session.add(msg)

        await session.commit()
        print(f"Seeded {len(tickets_data)} tickets successfully.")


if __name__ == "__main__":
    asyncio.run(seed())