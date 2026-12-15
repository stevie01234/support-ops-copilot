import type { ReviewRequest, ReviewResponse, RunResponse, Ticket, TicketListItem } from "../types/ticket";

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

export const startRun = async (
    ticketId: string,
    signal?: AbortSignal
): Promise<RunResponse> => {
    const res = await fetch(`${API_BASE}/runs`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ticket_id: ticketId }),
        signal,
    });

    if (!res.ok) {
        const data = await res.json().catch(() => null);
        throw new Error(data?.detail || "Failed to start copilot run");
    }

    return res.json();
}

export const submitReview = async (
    runId: string,
    payload: ReviewRequest,
    signal?: AbortSignal
): Promise<ReviewResponse> => {
    const res = await fetch(`${API_BASE}/runs/${runId}/review`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
        signal,
    });

    if (!res.ok) {
        const data = await res.json().catch(() => null);
        throw new Error(typeof data?.detail === "string" ? data.detail : "Review failed");
    }

    return res.json();
}