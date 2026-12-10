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