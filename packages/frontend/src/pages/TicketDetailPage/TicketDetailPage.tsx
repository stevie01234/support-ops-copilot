import { Link, useParams } from 'react-router';
import styles from './TicketDetailPage.module.css';
import { useEffect, useState } from 'react';
import type { Ticket } from '../../types/ticket';
import { fetchTicket } from '../../api/client';
import LoadingSpinner from '../../components/LoadingSpinner/LoadingSpinner';
import ErrorMessage from '../../components/ErrorMessage/ErrorMessage';
import Fact from '../../components/Fact/Fact';
import CopilotPanel from '../../components/CopilotPanel/CopilotPanel';

const TicketDetailPage = () => {
    const { id } = useParams<{ id: string }>();
    const [ticket, setTicket] = useState<Ticket | null>(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [attempts, setAttempts] = useState(0);

    useEffect(() => {
        if (!id) return;

        setLoading(true);
        setError(null);
        const controller = new AbortController();

        fetchTicket(id, controller.signal)
            .then(setTicket)
            .catch((err) => {
                if (controller.signal.aborted) return;
                setError(err.message);
            })
            .finally(() => {
                if (!controller.signal.aborted)
                    setLoading(false);
            });

        return () => controller.abort();
    }, [id, attempts]);

    const reloadTicket = async () => {
        if (!id) return;

        const controller = new AbortController();
        const data = await fetchTicket(id, controller.signal);
        setTicket(data);
    };

    const retry = () => setAttempts((n) => n + 1);

    if (loading)
        return <LoadingSpinner />;

    if (error)
        return <ErrorMessage message={error} onRetry={retry} />;

    if (!ticket)
        return <p>Ticket not found</p>;

    return (
        <div>
            <Link to="/" className={styles.backLink}>
                ← Back to tickets
            </Link>

            <div className={styles.layout}>
                {/* Conversation */}
                <div className={styles.card}>
                    <h1 className={styles.title}>{ticket.subject}</h1>
                    <div className={styles.meta}>
                        <span>Status: {ticket.status}</span>
                        <span>Priority: {ticket.priority}</span>
                        {ticket.category && <span>Category: {ticket.category}</span>}
                    </div>

                    <div className={styles.messages}>
                        {ticket.messages.map((message) => (
                            <div 
                                key={message.id}
                                className={`${styles.message} ${message.sender === "customer" ? styles.messageCustomer : styles.messageAgent}`}
                            >
                                <div className={styles.messageHeader}>
                                    <span className={styles.sender}>{message.sender}</span>
                                    <span>{new Date(message.created_at).toLocaleString()}</span>
                                </div>
                                <p className={styles.messageBody}>{message.body}</p>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Sidebar */}
                <div className={styles.sideBar}>
                    <div className={styles.card}>
                        <h2 className={styles.sidebarTitle}>Customer</h2>
                        {ticket.customer ? (
                            <dl className={styles.dl}>
                                <Fact label="Name" value={ticket.customer.name} />
                                <Fact label="Email" value={ticket.customer.email} />
                                <Fact label="Plan" value={ticket.customer.plan} />
                                <Fact label="Status" value={ticket.customer.account_status} />
                                {ticket.customer.notes && (
                                    <Fact label="Notes" value={ticket.customer.notes} />
                                )}
                            </dl>
                        ) : (
                            <p>No customer data</p>
                        )}
                    </div>
                </div>

                <CopilotPanel ticketId={ticket.id} onReviewComplete={reloadTicket} />
            </div>
        </div>
           
    );

}

export default TicketDetailPage;