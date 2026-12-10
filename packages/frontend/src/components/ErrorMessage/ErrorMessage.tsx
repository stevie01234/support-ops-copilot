import styles from './ErrorMessage.module.css';

type ErrorMessageProps = {
     message: string;
     onRetry?: () => void;
};

const ErrorMessage = (
    { message, onRetry }: ErrorMessageProps
) => {
    return (
        <div role="alert" className={styles.wrapper}>
            <p className={styles.message}>Error: {message}</p>

            {onRetry && (
                <button
                    type="button"
                    onClick={onRetry}
                    className={styles.button}
                >
                    Retry
                </button>
            )}
        </div>
    );
}

export default ErrorMessage;