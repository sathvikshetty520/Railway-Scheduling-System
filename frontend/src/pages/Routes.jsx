import { useEffect, useState } from 'react';
import { getRoutes, getRouteStations, getRouteTrains } from '../services/api';

function Routes() {
  const [routes, setRoutes] = useState([]);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);
  const [expanded, setExpanded] = useState(null);
  const [routeStations, setRouteStations] = useState({});
  const [routeTrains, setRouteTrains] = useState({});

  useEffect(() => {
    getRoutes()
      .then(setRoutes)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  const toggleExpand = async (routeId) => {
    if (expanded === routeId) {
      setExpanded(null);
      return;
    }
    setExpanded(routeId);
    try {
      if (!routeStations[routeId]) {
        const stations = await getRouteStations(routeId);
        setRouteStations((prev) => ({ ...prev, [routeId]: stations }));
      }
      if (!routeTrains[routeId]) {
        const trains = await getRouteTrains(routeId);
        setRouteTrains((prev) => ({ ...prev, [routeId]: trains }));
      }
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Routes & Network Paths</h1>
          <p>Multi-stop route trajectories, station distance metrics, and operating train allocations.</p>
        </div>
      </div>

      {error && <div className="error">⚠️ {error}</div>}

      <div className="table-container">
        {loading ? (
          <div className="loading-wrap">
            <span className="spinner"></span>
            Loading routes...
          </div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Route Name</th>
                <th>Total Distance</th>
                <th style={{ textAlign: 'right' }}>Route Map & Trains</th>
              </tr>
            </thead>
            <tbody>
              {routes.map((route) => (
                <>
                  <tr key={route.route_id}>
                    <td>
                      <strong>{route.route_name}</strong>
                    </td>
                    <td>
                      <span className="badge badge-info">{Number(route.total_distance).toLocaleString()} km</span>
                    </td>
                    <td style={{ textAlign: 'right' }}>
                      <button
                        type="button"
                        className="btn btn-secondary btn-sm"
                        onClick={() => toggleExpand(route.route_id)}
                      >
                        {expanded === route.route_id ? '▲ Hide Details' : '▼ View Route Details'}
                      </button>
                    </td>
                  </tr>
                  {expanded === route.route_id && (
                    <tr key={`${route.route_id}-details`} style={{ backgroundColor: '#f8fafc' }}>
                      <td colSpan="3" style={{ padding: '20px 28px' }}>
                        <div className="expanded-panel">
                          <h4 style={{ color: 'var(--primary)', marginBottom: 14 }}>
                            📍 Stations along {route.route_name}
                          </h4>
                          {routeStations[route.route_id] ? (
                            <div style={{ display: 'flex', flexDirection: 'column', gap: 10, marginBottom: 20 }}>
                              {routeStations[route.route_id].map((s, index) => (
                                <div
                                  key={s.station_code}
                                  style={{
                                    display: 'flex',
                                    alignItems: 'center',
                                    gap: 12,
                                    background: '#ffffff',
                                    border: '1px solid var(--slate-200)',
                                    borderRadius: 'var(--radius-md)',
                                    padding: '10px 16px',
                                    boxShadow: 'var(--shadow-xs)'
                                  }}
                                >
                                  <span
                                    style={{
                                      width: 24,
                                      height: 24,
                                      borderRadius: '50%',
                                      background: 'var(--primary-light)',
                                      color: 'var(--primary)',
                                      fontWeight: 700,
                                      fontSize: '0.8rem',
                                      display: 'flex',
                                      alignItems: 'center',
                                      justifyContent: 'center'
                                    }}
                                  >
                                    {s.sequence_number || index + 1}
                                  </span>
                                  <strong style={{ flex: 1 }}>{s.station_name}</strong>
                                  <span className="badge badge-type" style={{ fontFamily: 'var(--font-mono)' }}>
                                    {s.station_code}
                                  </span>
                                  <span style={{ color: 'var(--slate-500)', fontSize: '0.85rem' }}>
                                    {s.distance_from_origin} km from origin
                                  </span>
                                </div>
                              ))}
                            </div>
                          ) : (
                            <div className="loading-wrap" style={{ padding: 12 }}>
                              <span className="spinner"></span> Loading route stations...
                            </div>
                          )}

                          <h4 style={{ color: 'var(--slate-700)', marginBottom: 12 }}>
                            🚆 Operating Trains on this Route:
                          </h4>
                          {routeTrains[route.route_id] ? (
                            routeTrains[route.route_id].length > 0 ? (
                              <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
                                {routeTrains[route.route_id].map((t) => (
                                  <div
                                    key={t.train_number}
                                    style={{
                                      background: '#ffffff',
                                      border: '1px solid var(--slate-200)',
                                      padding: '8px 14px',
                                      borderRadius: 'var(--radius-md)',
                                      boxShadow: 'var(--shadow-xs)',
                                      display: 'flex',
                                      alignItems: 'center',
                                      gap: 8
                                    }}
                                  >
                                    <strong>{t.train_name}</strong>
                                    <span style={{ color: 'var(--slate-400)', fontSize: '0.85rem' }}>({t.train_number})</span>
                                    <span
                                      className={`badge ${
                                        t.status === 'Active'
                                          ? 'badge-active'
                                          : t.status === 'Delayed'
                                          ? 'badge-delayed'
                                          : 'badge-cancelled'
                                      }`}
                                    >
                                      {t.status}
                                    </span>
                                  </div>
                                ))}
                              </div>
                            ) : (
                              <p style={{ color: 'var(--slate-500)' }}>No trains currently scheduled on this route.</p>
                            )
                          ) : (
                            <div className="loading-wrap" style={{ padding: 12 }}>
                              <span className="spinner"></span> Loading operating trains...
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

export default Routes;
