import { useEffect, useState } from 'react';
import { getPassengers, createPassenger, deletePassenger, getPassengerTickets } from '../services/api';
import ConfirmModal from '../components/ConfirmModal';

const emptyForm = { first_name: '', last_name: '', phone: '', email: '' };

function Passengers() {
  const [passengers, setPassengers] = useState([]);
  const [form, setForm] = useState(emptyForm);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [loading, setLoading] = useState(true);
  const [confirmTarget, setConfirmTarget] = useState(null);
  const [expandedPassenger, setExpandedPassenger] = useState(null);
  const [tickets, setTickets] = useState({});

  const loadPassengers = () => {
    setLoading(true);
    getPassengers()
      .then(setPassengers)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadPassengers();
  }, []);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    try {
      await createPassenger(form);
      setSuccess(`Passenger ${form.first_name} ${form.last_name} registered successfully.`);
      setForm(emptyForm);
      loadPassengers();
    } catch (err) {
      setError(err.message);
    }
  };

  const toggleTickets = async (passengerId) => {
    if (expandedPassenger === passengerId) {
      setExpandedPassenger(null);
      return;
    }
    setExpandedPassenger(passengerId);
    if (!tickets[passengerId]) {
      try {
        const data = await getPassengerTickets(passengerId);
        setTickets((prev) => ({ ...prev, [passengerId]: data }));
      } catch (err) {
        setError(err.message);
      }
    }
  };

  const handleDeleteConfirmed = async () => {
    const passengerId = confirmTarget;
    setConfirmTarget(null);
    try {
      await deletePassenger(passengerId);
      loadPassengers();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Passengers</h1>
          <p>Register railway passengers and track booking histories.</p>
        </div>
      </div>

      {error && <div className="error">⚠️ {error}</div>}
      {success && <div className="success">✅ {success}</div>}

      <div className="form-card">
        <div className="form-card-title">
          <span>➕ Register New Passenger</span>
        </div>
        <form onSubmit={handleSubmit}>
          <input
            name="first_name"
            placeholder="First Name (e.g. Rahul)"
            value={form.first_name}
            onChange={handleChange}
            required
            style={{ flex: 1, minWidth: 150 }}
          />
          <input
            name="last_name"
            placeholder="Last Name (e.g. Verma)"
            value={form.last_name}
            onChange={handleChange}
            required
            style={{ flex: 1, minWidth: 150 }}
          />
          <input
            name="phone"
            placeholder="Phone (e.g. 9876543210)"
            value={form.phone}
            onChange={handleChange}
            required
            style={{ flex: 1, minWidth: 160 }}
          />
          <input
            name="email"
            type="email"
            placeholder="Email (e.g. rahul@example.com)"
            value={form.email}
            onChange={handleChange}
            style={{ flex: 1, minWidth: 200 }}
          />
          <button type="submit" className="btn">
            Register Passenger
          </button>
        </form>
      </div>

      <div className="table-container">
        {loading ? (
          <div className="loading-wrap">
            <span className="spinner"></span>
            Loading passengers...
          </div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Phone</th>
                <th>Email</th>
                <th style={{ textAlign: 'right' }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {passengers.map((p) => (
                <>
                  <tr key={p.passenger_id}>
                    <td>
                      <span className="badge badge-type" style={{ fontFamily: 'var(--font-mono)' }}>
                        #{p.passenger_id}
                      </span>
                    </td>
                    <td><strong>{p.first_name} {p.last_name}</strong></td>
                    <td>{p.phone}</td>
                    <td>{p.email || '—'}</td>
                    <td style={{ textAlign: 'right' }}>
                      <button
                        type="button"
                        className="btn btn-secondary btn-sm"
                        onClick={() => toggleTickets(p.passenger_id)}
                        style={{ marginRight: 8 }}
                      >
                        {expandedPassenger === p.passenger_id ? '▲ Hide Tickets' : '🎟️ View Tickets'}
                      </button>
                      <button
                        type="button"
                        className="btn btn-danger btn-sm"
                        onClick={() => setConfirmTarget(p.passenger_id)}
                      >
                        Delete
                      </button>
                    </td>
                  </tr>
                  {expandedPassenger === p.passenger_id && (
                    <tr key={`${p.passenger_id}-tickets`} style={{ backgroundColor: '#f8fafc' }}>
                      <td colSpan="5" style={{ padding: '16px 24px' }}>
                        <div className="expanded-panel">
                          <h4>Tickets for {p.first_name} {p.last_name}</h4>
                          {tickets[p.passenger_id] ? (
                            tickets[p.passenger_id].length > 0 ? (
                              <table>
                                <thead>
                                  <tr>
                                    <th>Ticket ID</th>
                                    <th>Train</th>
                                    <th>Booking Date</th>
                                    <th>Journey Date</th>
                                    <th>Fare</th>
                                    <th>Status</th>
                                  </tr>
                                </thead>
                                <tbody>
                                  {tickets[p.passenger_id].map((t) => (
                                    <tr key={t.ticket_id}>
                                      <td>#{t.ticket_id}</td>
                                      <td>{t.train_name} ({t.train_number})</td>
                                      <td>{t.booking_date}</td>
                                      <td>{t.journey_date}</td>
                                      <td>₹{t.fare}</td>
                                      <td>
                                        <span className={`badge ${t.ticket_status === 'Confirmed' ? 'badge-confirmed' : 'badge-cancelled'}`}>
                                          {t.ticket_status}
                                        </span>
                                      </td>
                                    </tr>
                                  ))}
                                </tbody>
                              </table>
                            ) : (
                              <p style={{ color: 'var(--slate-500)' }}>No tickets booked by this passenger.</p>
                            )
                          ) : (
                            <div className="loading-wrap" style={{ padding: 12 }}>
                              <span className="spinner"></span> Loading tickets...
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

      <ConfirmModal
        message={confirmTarget ? `Are you sure you want to delete passenger #${confirmTarget}?` : null}
        onConfirm={handleDeleteConfirmed}
        onCancel={() => setConfirmTarget(null)}
      />
    </div>
  );
}

export default Passengers;
