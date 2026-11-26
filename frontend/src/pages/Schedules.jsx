import { useEffect, useState } from 'react';
import { getSchedules } from '../services/api';

function Schedules() {
  const [schedules, setSchedules] = useState([]);
  const [dateFilter, setDateFilter] = useState('');
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadSchedules = (date) => {
    setLoading(true);
    getSchedules(date)
      .then(setSchedules)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadSchedules();
  }, []);

  const handleFilter = (e) => {
    e.preventDefault();
    loadSchedules(dateFilter || undefined);
  };

  const handleClear = () => {
    setDateFilter('');
    loadSchedules();
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Schedules & Timetables</h1>
          <p>Live departure and arrival timetable records for station stops.</p>
        </div>
      </div>

      {error && <div className="error">⚠️ {error}</div>}

      <div className="form-card">
        <div className="form-card-title">
          <span>📅 Filter Schedules by Date</span>
        </div>
        <form onSubmit={handleFilter}>
          <input
            type="date"
            value={dateFilter}
            onChange={(e) => setDateFilter(e.target.value)}
            style={{ width: 180 }}
          />
          <button type="submit" className="btn">
            Filter Date
          </button>
          {dateFilter && (
            <button type="button" className="btn btn-secondary" onClick={handleClear}>
              Clear Filter (Show All)
            </button>
          )}
        </form>
      </div>

      <div className="table-container">
        {loading ? (
          <div className="loading-wrap">
            <span className="spinner"></span>
            Loading timetable schedules...
          </div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Train</th>
                <th>Station Stop</th>
                <th>Date</th>
                <th>Arrival Time</th>
                <th>Departure Time</th>
              </tr>
            </thead>
            <tbody>
              {schedules.map((s) => (
                <tr key={s.schedule_id}>
                  <td>
                    <strong>{s.train_name}</strong>{' '}
                    <span style={{ color: 'var(--slate-400)', fontSize: '0.85rem' }}>({s.train_number})</span>
                  </td>
                  <td>
                    <span className="badge badge-info" style={{ marginRight: 6 }}>
                      {s.station_code}
                    </span>
                    <strong>{s.station_name}</strong>
                  </td>
                  <td><strong>{s.schedule_date}</strong></td>
                  <td>
                    {s.arrival_time ? (
                      <span style={{ fontFamily: 'var(--font-mono)' }}>{s.arrival_time}</span>
                    ) : (
                      <span style={{ color: 'var(--slate-400)' }}>Origin</span>
                    )}
                  </td>
                  <td>
                    {s.departure_time ? (
                      <span style={{ fontFamily: 'var(--font-mono)' }}>{s.departure_time}</span>
                    ) : (
                      <span style={{ color: 'var(--slate-400)' }}>Terminus</span>
                    )}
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

export default Schedules;
