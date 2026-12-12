import { useState, useEffect } from 'react';
import { getEvents, createEvent, updateEvent, deleteEvent } from '../services/api';
import { useToast } from '../components/Toast';

const EVENT_TYPES = [
  'Wedding',
  'Engagement',
  'Reception',
  'Birthday',
  'Anniversary',
  'Corporate',
  'Festival',
  'Other',
];
const STATUSES = ['Planning', 'Confirmed', 'In Progress', 'Completed', 'Cancelled'];

const fmt = (n) =>
  new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0,
  }).format(n);

const empty = {
  name: '',
  event_type: 'Wedding',
  description: '',
  event_date: '',
  venue: '',
  city: '',
  guest_count: 0,
  budget: 0,
  status: 'Planning',
};

export default function Events() {
  const [items, setItems] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ ...empty });
  const [editId, setEditId] = useState(null);
  const [search, setSearch] = useState('');
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(true);
  const toast = useToast();

  const load = () => {
    setLoading(true);
    getEvents()
      .then((r) => setItems(r.data))
      .catch(() => toast('Failed to load events', 'error'))
      .finally(() => setLoading(false));
  };
  useEffect(() => {
    load();
  }, []);

  const openNew = () => {
    setForm({ ...empty });
    setEditId(null);
    setErrors({});
    setShowModal(true);
  };
  const openEdit = (item) => {
    setForm({ ...item, event_date: item.event_date?.slice(0, 16) || '' });
    setEditId(item.id);
    setErrors({});
    setShowModal(true);
  };

  const validate = () => {
    const e = {};
    if (!form.name.trim()) e.name = 'Event name is required';
    if (!form.event_date) e.event_date = 'Date is required';
    if (Number(form.budget) < 0) e.budget = 'Budget cannot be negative';
    setErrors(e);
    return Object.keys(e).length === 0;
  };

  const save = async () => {
    if (!validate()) return;
    try {
      const payload = {
        ...form,
        guest_count: Number(form.guest_count),
        budget: Number(form.budget),
      };
      if (editId) await updateEvent(editId, payload);
      else await createEvent(payload);
      setShowModal(false);
      toast(editId ? 'Event updated successfully' : 'Event created successfully');
      load();
    } catch {
      toast('Failed to save event', 'error');
    }
  };

  const remove = async (id) => {
    if (!confirm('Delete this event? Associated costs and bids will also be removed.')) return;
    try {
      await deleteEvent(id);
      toast('Event deleted');
      load();
    } catch {
      toast('Failed to delete event', 'error');
    }
  };

  const set = (k, v) => {
    setForm((f) => ({ ...f, [k]: v }));
    setErrors((e) => ({ ...e, [k]: undefined }));
  };

  const filtered = items.filter(
    (e) =>
      e.name.toLowerCase().includes(search.toLowerCase()) ||
      e.event_type.toLowerCase().includes(search.toLowerCase()) ||
      (e.city || '').toLowerCase().includes(search.toLowerCase()) ||
      (e.venue || '').toLowerCase().includes(search.toLowerCase()),
  );

  if (loading) return <div className="spinner" />;

  return (
    <div>
      <div className="page-header">
        <h1>Events Management</h1>
        <div style={{ display: 'flex', gap: 12 }}>
          <input
            className="search-input"
            placeholder="Search events..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <button className="btn btn-primary" onClick={openNew}>
            + New Event
          </button>
        </div>
      </div>

      <div className="table-container">
        {filtered.length === 0 ? (
          <div className="empty-state">
            <p>
              {items.length === 0
                ? 'No events yet. Create your first event!'
                : 'No events match your search.'}
            </p>
          </div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Name</th>
                <th>Type</th>
                <th>Date</th>
                <th>Venue</th>
                <th>Guests</th>
                <th>Budget</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((e) => (
                <tr key={e.id}>
                  <td>
                    <strong>{e.name}</strong>
                  </td>
                  <td>{e.event_type}</td>
                  <td>
                    {new Date(e.event_date).toLocaleDateString('en-IN', {
                      day: 'numeric',
                      month: 'short',
                      year: 'numeric',
                    })}
                  </td>
                  <td>{[e.venue, e.city].filter(Boolean).join(', ') || '-'}</td>
                  <td>{e.guest_count.toLocaleString('en-IN')}</td>
                  <td>{fmt(e.budget)}</td>
                  <td>
                    <span className={`badge ${e.status.toLowerCase().replace(' ', '-')}`}>
                      {e.status}
                    </span>
                  </td>
                  <td className="actions">
                    <button className="btn btn-sm btn-secondary" onClick={() => openEdit(e)}>
                      Edit
                    </button>
                    <button className="btn btn-sm btn-danger" onClick={() => remove(e.id)}>
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h2>{editId ? 'Edit Event' : 'New Event'}</h2>
            <div className="form-group">
              <label>Event Name *</label>
              <input
                className={errors.name ? 'invalid' : ''}
                value={form.name}
                onChange={(e) => set('name', e.target.value)}
                placeholder="e.g. Sharma Wedding"
              />
              {errors.name && <div className="form-error">{errors.name}</div>}
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Event Type</label>
                <select value={form.event_type} onChange={(e) => set('event_type', e.target.value)}>
                  {EVENT_TYPES.map((t) => (
                    <option key={t}>{t}</option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label>Status</label>
                <select value={form.status} onChange={(e) => set('status', e.target.value)}>
                  {STATUSES.map((s) => (
                    <option key={s}>{s}</option>
                  ))}
                </select>
              </div>
            </div>
            <div className="form-group">
              <label>Date & Time *</label>
              <input
                className={errors.event_date ? 'invalid' : ''}
                type="datetime-local"
                value={form.event_date}
                onChange={(e) => set('event_date', e.target.value)}
              />
              {errors.event_date && <div className="form-error">{errors.event_date}</div>}
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Venue</label>
                <input
                  value={form.venue}
                  onChange={(e) => set('venue', e.target.value)}
                  placeholder="Venue name"
                />
              </div>
              <div className="form-group">
                <label>City</label>
                <input
                  value={form.city}
                  onChange={(e) => set('city', e.target.value)}
                  placeholder="City"
                />
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Guest Count</label>
                <input
                  type="number"
                  min="0"
                  value={form.guest_count}
                  onChange={(e) => set('guest_count', e.target.value)}
                />
              </div>
              <div className="form-group">
                <label>Budget (INR)</label>
                <input
                  className={errors.budget ? 'invalid' : ''}
                  type="number"
                  min="0"
                  value={form.budget}
                  onChange={(e) => set('budget', e.target.value)}
                />
                {errors.budget && <div className="form-error">{errors.budget}</div>}
              </div>
            </div>
            <div className="form-group">
              <label>Description</label>
              <textarea
                rows="3"
                value={form.description || ''}
                onChange={(e) => set('description', e.target.value)}
              />
            </div>
            <div className="form-actions">
              <button className="btn btn-secondary" onClick={() => setShowModal(false)}>
                Cancel
              </button>
              <button className="btn btn-primary" onClick={save}>
                Save Event
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
