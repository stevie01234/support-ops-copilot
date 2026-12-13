import { useState } from 'react';
import styles from './CopilotPanel.module.css';
import type { RunResponse } from '../../types/ticket';
import { startRun } from '../../api/client';
import LoadingSpinner from '../LoadingSpinner/LoadingSpinner';
import ErrorMessage from '../ErrorMessage/ErrorMessage';

type Props = {
    ticketId: string;
};

const CopilotPanel = ({ ticketId }: Props) => {
    const [run, setRun] = useState<RunResponse | null>(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const handleRun = async () => {
        setLoading(true);
        setError(null);
        const controller = new AbortController();

        try {
            const result = await startRun(ticketId, controller.signal);
            setRun(result);
        } catch (err) {
            if (controller.signal.aborted) 
                return;
            setError(err instanceof Error ? err.message : "Something went wrong");
        } finally {
            if (!controller.signal.aborted)
                setLoading(false)
        }
    };

    return (
        <div className={styles.panel}>
            <div className={styles.header}>
                <h2 className={styles.title}>Copilot</h2>
                <button
                    type="button"
                    className={styles.runButton}
                    onClick={handleRun}
                    disabled={loading}
                >
                    {loading ? "Running..." : run ? "Re-run" : "Run Copilot"}
                </button>
            </div>

            {loading && (
                <div className={styles.loadingWrap}>
                    <LoadingSpinner />
                </div>
            )}

            {error && <ErrorMessage message={error} onRetry={handleRun} />}

            {!loading && !error && !run && (
                <p className={styles.placeholder}>
                    Run the copilot to classify this ticket, retrieve knowledge, 
                    and draft a reply.
                </p>
            )}

            {run && !loading && (
                <div className={styles.results}>
                    {/* Classification */}
                    {run.classification && (
                        <section className={styles.section}>
                            <h3 className={styles.sectionTitle}>Classification</h3>
                            <div className={styles.metaRow}>
                                <span className={styles.pill}>{run.classification.category}</span>
                                <span className={styles.pill}>{run.classification.priority}</span>
                                <span className={styles.muted}>
                                    Confidence: {Math.round(run.classification.confidence * 100)}%
                                </span>
                            </div>
                            <p className={styles.text}>{run.classification.reasoning_summary}</p>
                        </section>
                    )}

                    {/* Evidence */}
                    <section className={styles.section}>
                        <h3 className={styles.sectionTitle}>
                            Retrieved evidence ({run.evidence.length})
                        </h3>
                        {run.evidence.length === 0 ? (
                            <p className={styles.muted}>No evidence retrieved.</p>
                        ) : (
                            <div className={styles.evidenceList}>
                                {run.evidence.map((item) => (
                                    <article key={item.chunk_id} className={styles.evidenceItem}>
                                        <div className={styles.evidenceHeader}>
                                            <strong>{item.article_title}</strong>
                                            <span className={styles.muted}>
                                                {Math.round(item.score * 100)}% · {item.category}
                                            </span>
                                        </div>
                                        <p className={styles.evidenceBody}>{item.content}</p>
                                    </article>
                                ))}
                            </div>
                        )}
                    </section>

                    {/* Draft */}
                    {run.draft && (
                        <section className={styles.section}>
                            <h3 className={styles.sectionTitle}>Suggested Reply</h3>
                            <p className={styles.muted}>
                                Draft confidence {Math.round(run.draft.confidence * 100)}%
                            </p>
                            <div className={styles.draftBox}>{run.draft.body}</div>
                            {run.draft.used_sources.length > 0 && (
                                <p className={styles.muted}>
                                    Sources: {run.draft.used_sources.join(", ")}
                                </p>
                            )}
                        </section>
                    )}

                    {/* Check */}
                    {run.check && (
                        <section className={styles.section}>
                            <h3 className={styles.sectionTitle}>Quality check</h3>
                            <div className={styles.metaRow}>
                                <span 
                                    className={`${styles.pill} ${
                                        run.check.ok ? styles.pillOk : styles.pillWarn
                                    }`}
                                >
                                    {run.check.ok ? "Looks good" : "Needs attention"}
                                </span>
                                {run.check.requires_human_review && (
                                    <span className={`${styles.pill} ${styles.pillWarn}`}>
                                        Human review recommended
                                    </span>
                                )}
                                <span className={styles.muted}>
                                    check confidence {Math.round(run.check.confidence * 100)}%
                                </span>
                            </div>
                            <p className={styles.text}>{run.check.summary}</p>
                            {run.check.issues.length > 0 && (
                                <ul className={styles.issueList}>
                                    {run.check.issues.map((issue) => (
                                        <li key={issue}>{issue}</li>
                                    ))}
                                </ul>
                            )}
                        </section>
                    )}
                </div>
            )}
        </div>
    );
}

export default CopilotPanel;