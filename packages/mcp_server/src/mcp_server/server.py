import json
from mcp.server import MCPServer

from mcp_server.db import SessionLocal
from mcp_server.tools.tickets import fetch_ticket, add_ticket_message as add_ticket_message_impl
from mcp_server.tools.knowledge import search_knowledge as search_knowledge_impl

mcp = MCPServer("support-ops-mcp")

@mcp.tool()
async def get_ticket(ticket_id: str) -> str:
    """
    Load a support ticket with customer context and message history.

    Args:
        ticket_id: UUID of the ticket to load.
    """
    async with SessionLocal() as session:
        ticket = await fetch_ticket(session, ticket_id)
        return json.dumps(ticket, ensure_ascii=False)


@mcp.tool()
async def add_ticket_message(
    ticket_id: str,
    body: str,
    sender: str = "agent",
) -> str:
    """
    Append a message to a ticket.
    Used after a human approves (or edits) a draft reply.
    sender should normally be 'agent'.

    Args:
        ticket_id: UUID of the ticket to load.
        body: Actual message content.
        Sender: Author of the message (agent or system).
    """
    async with SessionLocal() as session:
        result = await add_ticket_message_impl(
            session=session,
            ticket_id=ticket_id,
            body=body,
            sender=sender,
        )
        return json.dumps(result, ensure_ascii=False)


@mcp.tool()
async def search_knowledge(
    query: str,
    top_k: int = 5,
    category: str | None = None,
) -> str:
    """
    Semantic search over the help center knowledge base.

    Args:
        query: Natural language search query.
        top_k: Max number of chunks to return (1-10).
        category: Optional category filter (billing, account, technical, ...).
    """
    async with SessionLocal() as session:
        results = await search_knowledge_impl(
            session=session,
            query=query,
            top_k=top_k,
            category=category,
        )
        return json.dumps(results, ensure_ascii=False)


def main() -> None:
    # use stdio for MCP Clients
    mcp.run()


if __name__ == "__main__":
    main()