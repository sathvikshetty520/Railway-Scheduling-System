import { useEffect, useState } from 'react';
import { getDelays, recordDelay, getTrains, getStations } from '../services/api';

const emptyForm = { train_number: '', station_code: '', delay_minutes: '', reason: '' };

function Delays() {
  const [delays, setDelays] = useState([]);
  const [trains, setTrains] = useState([]);
  const [stations, setStations] = useState([]);
  const [form, setForm] = useState(emptyForm);
  const [error, setError] = useState(null);
  const [impact, setImpact] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadDelays = () => {
    setLoading(true);
    getDelays()
      .then(setDelays)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadDelays();
    getTrains().then(setTrains).catch((err) => setError(err.message));
    getStations().then(setStations).catch((err) => setError(err.message));
  }, []);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setImpact(null);
    try {
      const result = await recordDelay(form);
      setImpact(result);
      setForm(emptyForm);
      loadDelays();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Delays & Dynamic Scheduling</h1>
          <p>
            Log schedule disruptions. The database trigger automatically marks the train <strong>Delayed</strong> and dynamically recalculates downstream station arrival timings.
          </p>
        </div>
      </div>

      {error && <div className="error">⚠️ {error}</div>}

      <div className="form-card">
        <div className="form-card-title">
          <span>⚡ Record Train Delay</span>
        </div>
        <form onSubmit={handleSubmit}>
          <select name="train_number" value={form.train_number} onChange={handleChange} required style={{ flex: 1, minWidth: 200 }}>
            <option value="">Select Train</option>
            {trains.map((t) => (
              <option key={t.train_number} value={t.train_number}>
                {t.train_name} ({t.train_number})
              </option>
            ))}
          </select>
          <select name="station_code" value={form.station_code} onChange={handleChange} required style={{ flex: 1, minWidth: 200 }}>
            <option value="">Select Station Where Delay Occurred</option>
            {stations.map((s) => (
              <option key={s.station_code} value={s.station_code}>
                {s.station_name} ({s.station_code})
              </option>
            ))}
          </select>
          <input
            name="delay_minutes"
            type="number"
            placeholder="Delay Minutes (e.g. 45)"
            value={form.delay_minutes}
            onChange={handleChange}
            required
            style={{ width: 170 }}
          />
          <input
            name="reason"
            placeholder="Reason (e.g. Signal failure, Track work)"
            value={form.reason}
            onChange={handleChange}
            style={{ flex: 1, minWidth: 220 }}
          />
          <button type="submit" className="btn" style={{ background: '#f59e0b' }}>
            Record Delay & Recalculate
          </button>
        </form>
      </div>

      {impact && (
        <div className="card" style={{ marginBottom: 28, borderLeft: '4px solid #f59e0b', background: '#fffdfa' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 12 }}>
            <span style={{ fontSize: '1.4rem' }}>⚡</span>
            <div>
              <h3 style={{ margin: 0, fontSize: '1.1rem' }}>Dynamic Schedule Recalculation Triggered</h3>
              <p style={{ color: 'var(--slate-600)', fontSize: '0.9rem' }}>
                Train <strong>#{impact.train_status.train_number}</strong> status automatically set to{' '}
                <span className="badge badge-delayed"><span className="badge-dot"></span>{impact.train_status.status}</span>
              </p>
            </div>
          </div>

          <h4 style={{ fontSize: '0.95rem', margin: '16px 0 8px 0', color: 'var(--slate-700)' }}>
            Affected Downstream Schedules:
          </h4>
          {impact.affected_schedules.length === 0 ? (
            <p style={{ color: 'var(--slate-500)' }}>No upcoming schedules affected for today.</p>
          ) : (
            <div className="table-container" style={{ margin: 0 }}>
              <table>
                <thead>
                  <tr>
                    <th>Station Code</th>
                    <th>Date</th>
                    <th>Arrival Timing</th>
                    <th>Departure Timing</th>
                  </tr>
                </thead>
                <tbody>
                  {impact.affected_schedules.map((s) => (
                    <tr key={s.schedule_id}>
                      <td><strong>{s.station_code}</strong></td>
                      <td>{s.schedule_date}</td>
                      <td>
                        <span style={{ textDecoration: 'line-through', color: 'var(--slate-400)', marginRight: 6 }}>
                          {s.original_arrival || '—'}
                        </span>
                        → <strong style={{ color: '#d97706' }}>{s.updated_arrival || '—'}</strong>
                      </td>
                      <td>
                        <span style={{ textDecoration: 'line-through', color: 'var(--slate-400)', marginRight: 6 }}>
                          {s.original_departure || '—'}
                        </span>
                        → <strong style={{ color: '#d97706' }}>{s.updated_departure || '—'}</strong>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      <div className="table-container">
        {loading ? (
          <div className="loading-wrap">
            <span className="spinner"></span>
            Loading delay logs...
          </div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Delay ID</th>
                <th>Train</th>
                <th>Station</th>
                <th>Delay Time</th>
                <th>Reason</th>
                <th>Recorded Time</th>
              </tr>
            </thead>
            <tbody>
              {delays.map((d) => (
                <tr key={d.delay_id}>
                  <td>
                    <strong style={{ fontFamily: 'var(--font-mono)' }}>#{d.delay_id}</strong>
                  </td>
                  <td><strong>{d.train_name}</strong> <span style={{ color: 'var(--slate-400)', fontSize: '0.85rem' }}>({d.train_number})</span></td>
                  <td>{d.station_name}</td>
                  <td>
                    <span className="badge badge-delayed">
                      +{d.delay_minutes} min
                    </span>
                  </td>
                  <td>{d.reason || 'Not specified'}</td>
                  <td style={{ color: 'var(--slate-500)', fontSize: '0.85rem' }}>
                    {new Date(d.recorded_time).toLocaleString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}

export default Delays;
