from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.types import interrupt

from uuid import UUID
from datetime import datetime, timezone

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import settings
from app.db.session import engine
from app.models.ticket import Ticket, TicketMessage
from app.graph.state import CopilotState
from app.graph.schemas import TicketClassification, DraftResponse, CheckResult
from app.services.embeddings import embed_texts
from app.models.knowledge import KnowledgeChunk, KnowledgeArticle


llm = ChatAnthropic(
    model_name="claude-sonnet-5-5",
    api_key=settings.ANTHROPIC_API_KEY,
)


async def load_ticket(state: CopilotState) -> dict:
    """Fetch ticket + customer + message."""
    ticket_id = state["ticket_id"]

    async with AsyncSession(engine) as session:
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
            return {"error": f"Ticket {ticket_id} not found"}

        ticket_data = {
            "id": str(ticket_id),
            "subject": ticket.subject,
            "status": ticket.status,
            "priority": ticket.priority,
            "category": ticket.category,
            "messages": [
                {
                    "sender": m.sender,
                    "body": m.body,
                    "created_at": m.created_at.isoformat(),
                }
                for m in sorted(ticket.messages, key=lambda x: x.created_at)
            ],
        }

        customer_data = None
        if ticket.customer:
            customer_data = {
                "id": str(ticket.customer.id),
                "name": ticket.customer.name,
                "email": ticket.customer.email,
                "plan": ticket.customer.plan,
                "account_status": ticket.customer.account_status,
                "notes": ticket.customer.notes,
            }

        return {
            "ticket": ticket_data,
            "customer": customer_data,
            "error": None
        }


async def classify(state: CopilotState) -> dict:
    """Classify the ticket info category + priority with confidence."""
    ticket = state.get("ticket")
    if not ticket:
        return {"error": "No ticket loaded"}

    conversation = "\n".join(
        f"{m['sender'].upper()}: {m['body']}" for m in ticket["messages"]
    )

    system_prompt = """You are a support ticket classifier.
Analyze the ticket and return a structured classification.
Be conservative with the "urgent" - only use it for account lockouts, security
incidents, or complete service outages.
"""

    user_prompt = f"""Subject: {ticket['subject']}

Conversation:
{conversation}

Classify this ticket."""

    structured_llm = llm.with_structured_output(TicketClassification)

    result: TicketClassification = await structured_llm.ainvoke(
        [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]
    )

    return {
        "classification": {
            "category": result.category,
            "priority": result.priority,
            "confidence": result.confidence,
            "reasoning_summary": result.reasoning_summary,
        }
    }


async def retrieve(state: CopilotState) -> dict:
    """Retrieve relevant knowledge chunks based on the ticket + classification."""
    ticket = state.get("ticket")
    classification = state.get("classification")

    if not ticket:
        return {"evidence": []}

    # Search query
    query_parts = []
    if ticket["messages"]:
        last_customer_msg = next(
            (m["body"] for m in reversed(ticket["messages"]) if m["sender"] == "customer"),
            "",
        )
        query_parts.append(last_customer_msg)

    if classification:
        query_parts.append(classification["category"])

    query = " ".join(query_parts)

    # Embeddings + search
    query_embeddings = embed_texts([query])[0]

    async with AsyncSession(engine) as session:
        distance = KnowledgeChunk.embedding.cosine_distance(query_embeddings)

        statement = (
            select(KnowledgeArticle, KnowledgeChunk, distance.label("distance"))
            .join(KnowledgeArticle)
            .order_by(distance)
            .limit(5)
        )

        result = await session.exec(statement)
        rows = result.all()

        evidence = [
            {
                "chunk_id": str(chunk.id),
                "content": chunk.content,
                "score": round(1 - float(dist), 4),
                "article_title": article.title,
                "category": article.category,
                "source": article.source,
            }
            for article, chunk, dist in rows
        ]

        return {"evidence": evidence}


async def draft(state: CopilotState) -> dict:
    """Generate a grounded reply from the ticket + retrieved evidence"""
    ticket = state.get("ticket")
    customer = state.get("customer")
    classification = state.get("classification")
    evidence = state.get("evidence")

    if not ticket:
        return {"error": "No ticket found"}

    conversation = "\n".join(
        f"{m['sender'].upper()}: {m['body']}" for m in ticket["messages"]
    )

    evidence_text = "\n\n".join(
        f"[{i+1}] ({e['article_title']} - {e['category']}, score={e['score']})\n{e['content']}"
        for i, e in enumerate(evidence)
    ) or "No knowledge base evidence was retrieved."

    customer_context = ""
    if customer:
        customer_context = (
            f"Customer: {customer['name']} ({customer['email']})"
            f"Plan: {customer['plan']} | Account status: {customer['account_status']}\n"
            f"Notes: {customer['notes'] or '-'}\n"
        )

        system_prompt = """You are a support agent assistant.
Write a clear, professional, and helpful reply to the customer.

Rules:
- Ground every factual claim in the provided knowledge evidence.
- If the evidence is insufficient, say what you can and what you still need.
- Do not invent policies, pricing, or technical details.
- Keep the tone calm and concise.
- Do not include internal reasoning or chain-of-thought in the reply body.
"""
        
        user_prompt = f"""Ticket subject: {ticket['subject']}

{customer_context}
Conversations so far:
{conversation}

Classification:
- Category: {classification['category'] if classification else 'unknown'}
- Priority: {classification['priority'] if classification else 'unknown'}
- Notes: {classification['reasoning_summary'] if classification else '-'}

Knowledge evidence:
{evidence_text}

Write the suggested customer reply."""

        structured_llm = llm.with_structured_output(DraftResponse)

        result: DraftResponse = await structured_llm.ainvoke(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ]
        )

        return {
            "draft": {
                "body": result.body,
                "confidence": result.confidence,
                "used_sources": result.used_sources,
            }
        }


async def check(state: CopilotState) -> dict:
    """Verify the draft is grounded and flag ricky / low-confidence cases"""
    ticket = state.get("ticket")
    draft = state.get("draft")
    evidence = state.get("evidence")
    classification = state.get("classification")

    if not draft:
        return {
            "check": {
                "ok": False,
                "confidence": 0.0,
                "issues": ["No draft available to check"],
                "requires_human_review": True,
                "summary": "Draft is missing"
            }
        }

    evidence_text = "\n\n".join(
        f"[{i+1}] {e['article_title']}: {e['content']}"
        for i, e in enumerate(evidence)
    ) or "No evidence retrieved."

    system_prompt = """You are a quality and safety checker for support replies.
Evaluate whether the draft is well-grounded in the provided evidence and safe to show a human agent.

Flag issues when:
- The draft invents policies, pricing, or technical details not supported by evidence
- Evidence is weak or missing for important claims
- The case is sensitive (billing disputes, account restrictions, security, legal-ish language)
- Confidence should be low

Be concise and concrete in the issues list."""

    user_prompt = f"""Ticket subject: {ticket['subject'] if ticket else '-'}
Category: {classification['category'] if classification else 'unknown'}
Priority: {classification['priority'] if classification else 'unknown'}

Draft reply:
{draft['body']}

Draft self-reported confidence: {draft['confidence']}
Sources claimed by draft: {draft['used_sources']}

Evidence available:
{evidence_text}

Assess the draft."""

    structured_llm = llm.with_structured_output(CheckResult)

    result: CheckResult = await structured_llm.ainvoke(
        [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]
    )

    # Simple deterministic safety check on top of LLM check
    requires_review = result.requires_human_review
    if classification and classification.get("priority") in {"high", "urgent"}:
        requires_review = True
    if (draft.get("confidence") or 0) < 0.55:
        requires_review = True
    if result.confidence < 0.6:
        requires_review = True

    return {
        "check": {
            "ok": result.ok and not result.issues,
            "confidence": result.confidence,
            "issues": result.issues,
            "requires_human_review": requires_review,
            "summary": result.summary,
        }
    }

def wait_for_review(state: CopilotState) -> dict:
    """Pause the graph and wait for a human decision"""
    # Pauses execution until 'resume' is called with a decision payload
    decision = interrupt({
        "message": "Review the draft response",
        "draft": state.get("draft"),
        "check": state.get("check"),
        "classification": state.get("classification"),
    })

    # decision is provided on resume
    return {
        "review_decision": decision,
        "status": "running",
    }


async def record_reply(state: CopilotState) -> dict:
    """Persists the approved response to the ticket"""
    decision = state.get("review_decision") or {}
    action = decision.get("action")

    if action == "reject":
        return {
            "status": "rejected",
            "final_reply": None,
        }

    draft = state.get("draft") or {}
    final_body = decision.get("edited_body") or draft.get("body")

    if not final_body:
        return {
            "error": "No response body to record",
            "status": "rejected",
        }

    ticket_id = UUID(state.get("ticket_id"))

    async with AsyncSession(engine) as session:
        message = TicketMessage(
            ticket_id=ticket_id,
            sender="agent",
            body=final_body,
            created_at=datetime.now(timezone.utc),
        )
        session.add(message)
        await session.commit()

    return {
        "final_reply": final_body,
        "status": "completed",
    }