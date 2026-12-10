import { useEffect, useState } from 'react';
import styles from './TicketListPage.module.css';
import type { TicketListItem } from '../../types/ticket';
import { fetchTickets } from '../../api/client';
import LoadingSpinner from '../../components/LoadingSpinner/LoadingSpinner';
import ErrorMessage from '../../components/ErrorMessage/ErrorMessage';
import { Link } from 'react-router';

const TicketListPage = () => {
    const [tickets, setTickets] = useState<TicketListItem[]>([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [attempts, setAttempts] = useState(0);

    useEffect(() => {
        setLoading(true);
        setError(null);
        const controller = new AbortController();

        fetchTickets(controller.signal)
            .then(setTickets)
            .catch((err) => {
                if (controller.signal.aborted)  
                    return; 
                setError(err.message);
            })
            .finally(() => {
                if (!controller.signal.aborted) 
                    setLoading(false);
            });
        
        return () => controller.abort();
    }, [attempts]);

    const retry = () => setAttempts((n) => n + 1);

    if (loading)
        return <LoadingSpinner />;

    if (error)
        return <ErrorMessage message={error} onRetry={retry} />;

    return (
        <div>
            <div className={styles.header}>
                <h1 className={styles.title}>Tickets</h1>
                <span className={styles.count}>{tickets.length} tickets</span>
            </div>

            <div className={styles.tableWrapper}>
                <table className={styles.table}>
                    <thead>
                        <tr>
                            <th>Subject</th>
                            <th>Customer</th>
                            <th>Priority</th>
                            <th>Status</th>
                            <th>Category</th>
                        </tr>
                    </thead>
                    <tbody>
                        {tickets.map((ticket) => (
                            <tr key={ticket.id}>
                                <td>
                                    <Link 
                                        to={`/tickets/${ticket.id}`}
                                        className={styles.subjectLink}
                                    >
                                        {ticket.subject}
                                    </Link>
                                </td>
                                <td>{ticket.customer_name}</td>
                                <td>
                                    <span className={`${styles.badge} ${styles[`priority${capitalize(ticket.priority)}`]}`}>
                                        {ticket.priority}
                                    </span>
                                </td>
                                <td>
                                    <span className={`${styles.badge} ${styles[`status${capitalize(ticket.status)}`]}`}>
                                        {ticket.status}
                                    </span>
                                </td>
                                <td>{ticket.category}</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    );
}

const capitalize = (str: string) => {
    return str.charAt(0).toLocaleUpperCase() + str.slice(1);
}

export default TicketListPage;