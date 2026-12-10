import styles from './LoadingSpinner.module.css';

const LoadingSpinner = () => {
    return (
        <div role="status" aria-label="Loading" className={styles.spinner}>
            <span></span>
            <span></span>
            <span></span>
            <span></span>
        </div>
    );
}

export default LoadingSpinner;