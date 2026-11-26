import { useEffect, useState } from 'react';
import { getTickets, bookTicket, updateTicketStatus, getPassengers, getTrains } from '../services/api';
import ConfirmModal from '../components/ConfirmModal';

const emptyForm = { passenger_id: '', train_number: '', journey_date: '', fare: '' };

function Tickets() {
  const [tickets, setTickets] = useState([]);
  const [passengers, setPassengers] = useState([]);
  const [trains, setTrains] = useState([]);
  const [form, setForm] = useState(emptyForm);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const [loading, setLoading] = useState(true);
  const [confirmTarget, setConfirmTarget] = useState(null);

  const loadTickets = () => {
    setLoading(true);
    getTickets()
      .then(setTickets)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadTickets();
    getPassengers().then(setPassengers).catch((err) => setError(err.message));
    getTrains().then(setTrains).catch((err) => setError(err.message));
  }, []);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    try {
      const newTicket = await bookTicket(form);
      setSuccess(`Ticket #${newTicket.ticket_id} booked successfully.`);
      setForm(emptyForm);
      loadTickets();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleCancelConfirmed = async () => {
    const ticketId = confirmTarget;
    setConfirmTarget(null);
    try {
      await updateTicketStatus(ticketId, 'Cancelled');
      setSuccess(`Ticket #${ticketId} cancelled successfully.`);
      loadTickets();
    } catch (err) {
      setError(err.message);
    }
  };

  const getTicketBadge = (status) => {
    switch (status) {
      case 'Confirmed':
        return <span className="badge badge-confirmed"><span className="badge-dot"></span>Confirmed</span>;
      case 'Waitlisted':
        return <span className="badge badge-waitlisted"><span className="badge-dot"></span>Waitlisted</span>;
      case 'Cancelled':
        return <span className="badge badge-cancelled"><span className="badge-dot"></span>Cancelled</span>;
      default:
        return <span className="badge badge-info">{status}</span>;
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Tickets & Reservations</h1>
          <p>Book new train journeys, view reservation status, and handle cancellations.</p>
        </div>
      </div>

      {error && <div className="error">⚠️ {error}</div>}
      {success && <div className="success">✅ {success}</div>}

      <div className="form-card">
        <div className="form-card-title">
          <span>🎟️ Book New Ticket</span>
        </div>
        <form onSubmit={handleSubmit}>
          <select name="passenger_id" value={form.passenger_id} onChange={handleChange} required style={{ flex: 1, minWidth: 200 }}>
            <option value="">Select Passenger</option>
            {passengers.map((p) => (
              <option key={p.passenger_id} value={p.passenger_id}>
                {p.first_name} {p.last_name} ({p.phone})
              </option>
            ))}
          </select>
          <select name="train_number" value={form.train_number} onChange={handleChange} required style={{ flex: 1, minWidth: 220 }}>
            <option value="">Select Train</option>
            {trains.map((t) => (
              <option key={t.train_number} value={t.train_number}>
                {t.train_name} ({t.train_number}) — {t.capacity} seats
              </option>
            ))}
          </select>
          <input
            name="journey_date"
            type="date"
            value={form.journey_date}
            onChange={handleChange}
            required
            style={{ width: 160 }}
          />
          <input
            name="fare"
            type="number"
            step="0.01"
            placeholder="Fare (₹)"
            value={form.fare}
            onChange={handleChange}
            required
            style={{ width: 140 }}
          />
          <button type="submit" className="btn">
            Confirm Booking
          </button>
        </form>
      </div>

      <div className="table-container">
        {loading ? (
          <div className="loading-wrap">
            <span className="spinner"></span>
            Loading tickets...
          </div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Ticket ID</th>
                <th>Passenger</th>
                <th>Train</th>
                <th>Booking Date</th>
                <th>Journey Date</th>
                <th>Fare</th>
                <th>Status</th>
                <th style={{ textAlign: 'right' }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {tickets.map((t) => (
                <tr key={t.ticket_id}>
                  <td>
                    <strong style={{ fontFamily: 'var(--font-mono)' }}>#{t.ticket_id}</strong>
                  </td>
                  <td><strong>{t.first_name} {t.last_name}</strong></td>
                  <td>{t.train_name} <span style={{ color: 'var(--slate-400)', fontSize: '0.85rem' }}>({t.train_number})</span></td>
                  <td>{t.booking_date}</td>
                  <td><strong>{t.journey_date}</strong></td>
                  <td>₹{Number(t.fare).toLocaleString()}</td>
                  <td>{getTicketBadge(t.ticket_status)}</td>
                  <td style={{ textAlign: 'right' }}>
                    {t.ticket_status !== 'Cancelled' ? (
                      <button
                        type="button"
                        className="btn btn-danger btn-sm"
                        onClick={() => setConfirmTarget(t.ticket_id)}
                      >
                        Cancel Ticket
                      </button>
                    ) : (
                      <span style={{ color: 'var(--slate-400)', fontSize: '0.85rem' }}>—</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      <ConfirmModal
        message={confirmTarget ? `Are you sure you want to cancel Ticket #${confirmTarget}?` : null}
        onConfirm={handleCancelConfirmed}
        onCancel={() => setConfirmTarget(null)}
      />
    </div>
  );
}

export default Tickets;
