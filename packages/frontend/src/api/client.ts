import type { Ticket, TicketListItem } from "../types/ticket";

const API_BASE = "http://localhost:8000/api";

export const fetchTickets = async (
    signal: AbortSignal
): Promise<TicketListItem[]> => {
    const res = await fetch(`${API_BASE}/tickets`, { signal });

    if (!res.ok)
        throw new Error("Failed to fetch tickets");

    return res.json();
}

export const fetchTicket = async (
    id: string,
    signal: AbortSignal
): Promise<Ticket> => {
    const res = await fetch(`${API_BASE}/tickets/${id}`, { signal });

    if (!res.ok)
        throw new Error(`Failed to fetch ticket with id: ${id}`);

    return res.json();
}