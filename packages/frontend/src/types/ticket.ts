export type TicketStatus = "open" | "pending" | "resolved" | "closed";
export type TicketPriority = "low" | "medium" | "high" | "urgent";

export interface TicketListItem {
    id: string;
    subject: string;
    status: TicketStatus;
    priority: TicketPriority;
    category: string | null;
    created_at: string;
    customer_name: string | null;
}

export interface Customer {
    id: string;
    name: string;
    email: string;
    plan: string;
    account_status: string;
    notes: string | null;
}

export interface TicketMessage {
    id: string;
    sender: "customer" | "agent" | "system";
    body: string;
    created_at: string;
}

export interface Ticket {
    id: string;
    subject: string;
    status: TicketStatus;
    priority: TicketPriority;
    category: string | null;
    created_at: string;
    updated_at: string;
    customer: Customer | null;
    messages: TicketMessage[];
}

export type RunResponse = {
    ticket_id: string;
    classification: {
        category: string;
        priority: string;
        confidence: number;
        reasoning_summary: string;
    } | null;
    evidence: Array<{
        chunk_id: string;
        content: string;
        score: number;
        article_title: string
        category: string;
        source: string;
    }>;
    draft: {
        body: string;
        confidence: number;
        used_sources: string[];
    } | null;
    check: {
        ok: boolean;
        confidence: number;
        issues: string[];
        requires_human_review: boolean;
        summary: string;
    } | null;
    error: string | null;
};

export type ReviewRequest = {
    action: "approve" | "edit" | "reject";
    edited_body?: string;
    note?: string;
};

export type ReviewResponse = {
    run_id: string;
    status: "running" | "waiting_review" | "completed" | "rejected";
    final_reply?: string;
};