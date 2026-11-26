import { useEffect, useState } from 'react';
import { getDashboardSummary } from '../services/api';
import { Link } from 'react-router-dom';

function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    getDashboardSummary()
      .then(setSummary)
      .catch((err) => setError(err.message));
  }, []);

  if (error) return <div className="error">⚠️ Error loading dashboard: {error}</div>;
  if (!summary) {
    return (
      <div className="loading-wrap">
        <span className="spinner"></span>
        Loading dashboard metrics...
      </div>
    );
  }

  const cards = [
    { label: 'Total Trains', value: summary.total_trains, icon: '🚆', color: 'blue', link: '/trains' },
    { label: 'Total Stations', value: summary.total_stations, icon: '🚉', color: 'purple', link: '/stations' },
    { label: 'Active Trains', value: summary.active_trains, icon: '🟢', color: 'green', link: '/trains' },
    { label: 'Delayed Trains', value: summary.delayed_trains, icon: '⚠️', color: 'amber', link: '/delays' },
    { label: 'Tickets Booked Today', value: summary.tickets_booked_today, icon: '🎟️', color: 'blue', link: '/tickets' },
    { label: 'Total Revenue', value: `₹${Number(summary.total_revenue || 0).toLocaleString()}`, icon: '💰', color: 'green', link: '/reports' },
  ];

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Operations Overview</h1>
          <p>Real-time railway network metrics and dynamic scheduling telemetry.</p>
        </div>
      </div>

      <div className="card-grid">
        {cards.map((card) => (
          <Link to={card.link} key={card.label} style={{ textDecoration: 'none' }}>
            <div className="card">
              <div className="card-stat">
                <div>
                  <p className="card-label">{card.label}</p>
                  <p className="card-value">{card.value}</p>
                </div>
                <div className={`card-stat-icon ${card.color}`}>{card.icon}</div>
              </div>
            </div>
          </Link>
        ))}
      </div>

      <div className="card" style={{ marginTop: 24 }}>
        <h3 style={{ marginBottom: 12, fontSize: '1.15rem' }}>Quick Shortcuts</h3>
        <p style={{ color: 'var(--slate-500)', marginBottom: 20 }}>
          Manage core database entities and trigger dynamic schedule adjustments.
        </p>
        <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
          <Link to="/tickets">
            <button type="button" className="btn">
              🎟️ Book Ticket
            </button>
          </Link>
          <Link to="/delays">
            <button type="button" className="btn btn-secondary">
              ⚠️ Record Delay & Recalculate
            </button>
          </Link>
          <Link to="/schedules">
            <button type="button" className="btn btn-secondary">
              📅 View Today's Schedules
            </button>
          </Link>
          <Link to="/reports">
            <button type="button" className="btn btn-secondary">
              📊 Analytics & Revenue
            </button>
          </Link>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
