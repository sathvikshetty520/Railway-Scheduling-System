import { useEffect, useState } from 'react';
import { getStations, getStationPlatforms } from '../services/api';

function Stations() {
  const [stations, setStations] = useState([]);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);
  const [platforms, setPlatforms] = useState({});
  const [expanded, setExpanded] = useState(null);

  useEffect(() => {
    getStations()
      .then(setStations)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  const toggleExpand = async (stationCode) => {
    if (expanded === stationCode) {
      setExpanded(null);
      return;
    }
    setExpanded(stationCode);
    if (!platforms[stationCode]) {
      try {
        const data = await getStationPlatforms(stationCode);
        setPlatforms((prev) => ({ ...prev, [stationCode]: data }));
      } catch (err) {
        setError(err.message);
      }
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Stations</h1>
          <p>Railway junctions, terminals, and operational platform capacities.</p>
        </div>
      </div>

      {error && <div className="error">⚠️ {error}</div>}

      <div className="table-container">
        {loading ? (
          <div className="loading-wrap">
            <span className="spinner"></span>
            Loading stations...
          </div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Station Code</th>
                <th>Station Name</th>
                <th>City</th>
                <th>State</th>
                <th style={{ textAlign: 'right' }}>Platforms</th>
              </tr>
            </thead>
            <tbody>
              {stations.map((station) => (
                <>
                  <tr key={station.station_code}>
                    <td>
                      <span className="badge badge-info" style={{ fontFamily: 'var(--font-mono)' }}>
                        {station.station_code}
                      </span>
                    </td>
                    <td><strong>{station.station_name}</strong></td>
                    <td>{station.city}</td>
                    <td>{station.state}</td>
                    <td style={{ textAlign: 'right' }}>
                      <button
                        type="button"
                        className="btn btn-secondary btn-sm"
                        onClick={() => toggleExpand(station.station_code)}
                      >
                        {expanded === station.station_code ? '▲ Hide Platforms' : '▼ View Platforms'}
                      </button>
                    </td>
                  </tr>
                  {expanded === station.station_code && (
                    <tr key={`${station.station_code}-platforms`} style={{ backgroundColor: '#f8fafc' }}>
                      <td colSpan="5" style={{ padding: '16px 24px' }}>
                        <div className="expanded-panel">
                          <h4>Platforms at {station.station_name} ({station.station_code})</h4>
                          {platforms[station.station_code] ? (
                            platforms[station.station_code].length > 0 ? (
                              <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
                                {platforms[station.station_code].map((p) => (
                                  <div
                                    key={p.platform_id}
                                    style={{
                                      background: '#ffffff',
                                      border: '1px solid var(--slate-200)',
                                      padding: '8px 14px',
                                      borderRadius: 'var(--radius-md)',
                                      boxShadow: 'var(--shadow-xs)'
                                    }}
                                  >
                                    <strong>Platform {p.platform_number}</strong>
                                    <span style={{ color: 'var(--slate-500)', marginLeft: 6, fontSize: '0.8rem' }}>
                                      ({p.platform_type})
                                    </span>
                                  </div>
                                ))}
                              </div>
                            ) : (
                              <p style={{ color: 'var(--slate-500)' }}>No platforms assigned.</p>
                            )
                          ) : (
                            <div className="loading-wrap" style={{ padding: 12 }}>
                              <span className="spinner"></span> Loading platforms...
                            </div>
                          )}
                        </div>
                      </td>
                    </tr>
                  )}
                </>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}

export default Stations;
