import { Link, Route, Routes } from 'react-router';
import styles from './App.module.css';
import TicketListPage from './pages/TicketListPage/TicketListPage';
import TicketDetailPage from './pages/TicketDetailPage/TicketDetailPage';

const App = () => {
  return (
    <div className={styles.app}>
      <header className={styles.header}>
        <div className={styles.headerInner}>
          <Link to="/" className={styles.logo}>
            Support Operations Pilot
          </Link>
          <span className={styles.badge}>Portfolio Demo</span>
        </div>
      </header>

      <main className={styles.main}>
        <Routes>
          <Route path="/" element={<TicketListPage />} />
          <Route path="/tickets/:id" element={<TicketDetailPage />} />
        </Routes>
      </main>
    </div>
  );
}

export default App;