import { useEffect, useState } from 'react';
import { getTrainsByDelayCount, getRevenuePerTrain, getLongestDelays } from '../services/api';

function Reports() {
  const [delayStats, setDelayStats] = useState([]);
  const [revenue, setRevenue] = useState([]);
  const [longestDelays, setLongestDelays] = useState([]);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([getTrainsByDelayCount(), getRevenuePerTrain(), getLongestDelays()])
      .then(([delays, rev, longest]) => {
        setDelayStats(delays);
        setRevenue(rev);
        setLongestDelays(longest);
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="loading-wrap">
        <span className="spinner"></span>
        Loading analytics & reports...
      </div>
    );
  }

  const totalCalculatedRevenue = revenue.reduce((acc, curr) => acc + Number(curr.revenue || 0), 0);

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Analytics & Reports</h1>
          <p>Database queries aggregating revenue, delay frequency, and station congestion metrics.</p>
        </div>
      </div>

      {error && <div className="error">⚠️ {error}</div>}

      <div className="card-grid" style={{ marginBottom: 28 }}>
        <div className="card">
          <div className="card-stat">
            <div>
              <p className="card-label">Cumulative Ticket Revenue</p>
              <p className="card-value">₹{totalCalculatedRevenue.toLocaleString()}</p>
            </div>
            <div className="card-stat-icon green">💰</div>
          </div>
        </div>
        <div className="card">
          <div className="card-stat">
            <div>
              <p className="card-label">Trains with Logged Delays</p>
              <p className="card-value">{delayStats.length}</p>
            </div>
            <div className="card-stat-icon amber">⚠️</div>
          </div>
        </div>
        <div className="card">
          <div className="card-stat">
            <div>
              <p className="card-label">Logged Incidents</p>
              <p className="card-value">{longestDelays.length}</p>
            </div>
            <div className="card-stat-icon purple">📊</div>
          </div>
        </div>
      </div>

      <div style={{ marginBottom: 36 }}>
        <h2 style={{ fontSize: '1.25rem', marginBottom: 14 }}>💰 Revenue per Train</h2>
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Train</th>
                <th>Tickets Sold (Confirmed)</th>
                <th style={{ textAlign: 'right' }}>Total Revenue</th>
              </tr>
            </thead>
            <tbody>
              {revenue.map((r) => (
                <tr key={r.train_number}>
                  <td>
                    <strong>{r.train_name}</strong>{' '}
                    <span style={{ color: 'var(--slate-400)', fontSize: '0.85rem' }}>({r.train_number})</span>
                  </td>
                  <td>{r.tickets_sold} tickets</td>
                  <td style={{ textAlign: 'right' }}>
                    <strong style={{ color: '#059669', fontSize: '1.05rem' }}>
                      ₹{Number(r.revenue).toLocaleString()}
                    </strong>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div style={{ marginBottom: 36 }}>
        <h2 style={{ fontSize: '1.25rem', marginBottom: 14 }}>⏱️ Train Delay Statistics</h2>
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Train</th>
                <th>Incidents Count</th>
                <th style={{ textAlign: 'right' }}>Cumulative Lost Time</th>
              </tr>
            </thead>
            <tbody>
              {delayStats.map((d) => (
                <tr key={d.train_number}>
                  <td>
                    <strong>{d.train_name}</strong>{' '}
                    <span style={{ color: 'var(--slate-400)', fontSize: '0.85rem' }}>({d.train_number})</span>
                  </td>
                  <td>
                    <span className="badge badge-delayed">{d.delay_count} delays</span>
                  </td>
                  <td style={{ textAlign: 'right' }}>
                    <strong>{d.total_delay_minutes} minutes</strong>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div>
        <h2 style={{ fontSize: '1.25rem', marginBottom: 14 }}>⚠️ Longest Delay Records</h2>
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Train</th>
                <th>Station</th>
                <th>Duration</th>
                <th>Recorded Cause</th>
              </tr>
            </thead>
            <tbody>
              {longestDelays.map((d) => (
                <tr key={d.delay_id}>
                  <td>
                    <strong>{d.train_name}</strong>{' '}
                    <span style={{ color: 'var(--slate-400)', fontSize: '0.85rem' }}>({d.train_number})</span>
                  </td>
                  <td><strong>{d.station_name}</strong></td>
                  <td>
                    <span className="badge badge-cancelled" style={{ fontSize: '0.85rem' }}>
                      +{d.delay_minutes} min
                    </span>
                  </td>
                  <td>{d.reason || 'General maintenance'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

export default Reports;
