import styles from './Fact.module.css';


type FactProps = {
    label: string;
    value: string;
};

const Fact = (
    { label, value }: FactProps
) => {
    return (
        <div>
            <dt className={styles.dt}>{label}</dt>
            <dd className={styles.dd}>{value}</dd>
        </div>
    );
}

export default Fact;
