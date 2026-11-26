import { useEffect, useState } from 'react';
import { getTrains, createTrain, updateTrain, deleteTrain } from '../services/api';
import ConfirmModal from '../components/ConfirmModal';

const emptyForm = { train_number: '', train_name: '', train_type: 'Express', capacity: '', status: 'Active' };

function Trains() {
  const [trains, setTrains] = useState([]);
  const [form, setForm] = useState(emptyForm);
  const [editing, setEditing] = useState(false);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);
  const [confirmTarget, setConfirmTarget] = useState(null);

  const loadTrains = () => {
    setLoading(true);
    getTrains()
      .then(setTrains)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadTrains();
  }, []);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    try {
      if (editing) {
        await updateTrain(form.train_number, form);
      } else {
        await createTrain(form);
      }
      setForm(emptyForm);
      setEditing(false);
      loadTrains();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleEdit = (train) => {
    setForm(train);
    setEditing(true);
  };

  const handleCancel = () => {
    setForm(emptyForm);
    setEditing(false);
  };

  const handleDeleteConfirmed = async () => {
    const trainNumber = confirmTarget;
    setConfirmTarget(null);
    try {
      await deleteTrain(trainNumber);
      loadTrains();
    } catch (err) {
      setError(err.message);
    }
  };

  const getStatusBadge = (status) => {
    switch (status) {
      case 'Active':
        return <span className="badge badge-active"><span className="badge-dot"></span>Active</span>;
      case 'Delayed':
        return <span className="badge badge-delayed"><span className="badge-dot"></span>Delayed</span>;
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
          <h1>Trains</h1>
          <p>Register, update, and manage train network fleets.</p>
        </div>
      </div>

      {error && <div className="error">⚠️ {error}</div>}

      <div className="form-card">
        <div className="form-card-title">
          <span>{editing ? '✏️ Edit Train' : '➕ Register New Train'}</span>
        </div>
        <form onSubmit={handleSubmit}>
          <input
            name="train_number"
            placeholder="Train Number (e.g. 12951)"
            value={form.train_number}
            onChange={handleChange}
            disabled={editing}
            required
            style={{ width: 170 }}
          />
          <input
            name="train_name"
            placeholder="Train Name (e.g. Rajdhani Express)"
            value={form.train_name}
            onChange={handleChange}
            required
            style={{ flex: 1, minWidth: 220 }}
          />
          <select name="train_type" value={form.train_type} onChange={handleChange} style={{ width: 150 }}>
            <option>Express</option>
            <option>Superfast</option>
            <option>Passenger</option>
            <option>Suburban</option>
            <option>Freight</option>
          </select>
          <input
            name="capacity"
            type="number"
            placeholder="Capacity (e.g. 1200)"
            value={form.capacity}
            onChange={handleChange}
            required
            style={{ width: 160 }}
          />
          <select name="status" value={form.status} onChange={handleChange} style={{ width: 140 }}>
            <option>Active</option>
            <option>Delayed</option>
            <option>Cancelled</option>
            <option>Maintenance</option>
          </select>
          <button type="submit" className="btn">
            {editing ? 'Update Train' : 'Add Train'}
          </button>
          {editing && (
            <button type="button" className="btn btn-secondary" onClick={handleCancel}>
              Cancel
            </button>
          )}
        </form>
      </div>

      <div className="table-container">
        {loading ? (
          <div className="loading-wrap">
            <span className="spinner"></span>
            Loading train fleets...
          </div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Train Number</th>
                <th>Name</th>
                <th>Type</th>
                <th>Capacity</th>
                <th>Status</th>
                <th style={{ textAlign: 'right' }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {trains.map((train) => (
                <tr key={train.train_number}>
                  <td>
                    <strong style={{ fontFamily: 'var(--font-mono)' }}>{train.train_number}</strong>
                  </td>
                  <td><strong>{train.train_name}</strong></td>
                  <td>
                    <span className="badge badge-type">{train.train_type}</span>
                  </td>
                  <td>{Number(train.capacity).toLocaleString()} seats</td>
                  <td>{getStatusBadge(train.status)}</td>
                  <td style={{ textAlign: 'right' }}>
                    <button
                      type="button"
                      className="btn btn-secondary btn-sm"
                      onClick={() => handleEdit(train)}
                      style={{ marginRight: 8 }}
                    >
                      Edit
                    </button>
                    <button
                      type="button"
                      className="btn btn-danger btn-sm"
                      onClick={() => setConfirmTarget(train.train_number)}
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      <ConfirmModal
        message={confirmTarget ? `Are you sure you want to delete train #${confirmTarget}?` : null}
        onConfirm={handleDeleteConfirmed}
        onCancel={() => setConfirmTarget(null)}
      />
    </div>
  );
}

export default Trains;
