import { useState, useEffect } from 'react';
import { getEvents, createEvent, updateEvent, deleteEvent } from '../services/api';

const EVENT_TYPES = ['Wedding', 'Engagement', 'Reception', 'Birthday', 'Anniversary', 'Corporate', 'Festival', 'Other'];
const STATUSES = ['Planning', 'Confirmed', 'In Progress', 'Completed', 'Cancelled'];

const fmt = (n) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(n);

const empty = { name: '', event_type: 'Wedding', description: '', event_date: '', venue: '', city: '', guest_count: 0, budget: 0, status: 'Planning' };

export default function Events() {
  const [items, setItems] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ ...empty });
  const [editId, setEditId] = useState(null);

  const load = () => getEvents().then(r => setItems(r.data)).catch(() => {});
  useEffect(() => { load(); }, []);

  const openNew = () => { setForm({ ...empty }); setEditId(null); setShowModal(true); };
  const openEdit = (item) => {
    setForm({ ...item, event_date: item.event_date?.slice(0, 16) || '' });
    setEditId(item.id);
    setShowModal(true);
  };

  const save = async () => {
    const payload = { ...form, guest_count: Number(form.guest_count), budget: Number(form.budget) };
    if (editId) await updateEvent(editId, payload);
    else await createEvent(payload);
    setShowModal(false);
    load();
  };

  const remove = async (id) => {
    if (!confirm('Delete this event?')) return;
    await deleteEvent(id);
    load();
  };

  const set = (k, v) => setForm(f => ({ ...f, [k]: v }));

  return (
    <div>
      <div className="page-header">
        <h1>Events Management</h1>
        <button className="btn btn-primary" onClick={openNew}>+ New Event</button>
      </div>

      <div className="table-container">
        {items.length === 0 ? (
          <div className="empty-state"><p>No events yet. Create your first event!</p></div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Name</th><th>Type</th><th>Date</th><th>Venue</th><th>Guests</th><th>Budget</th><th>Status</th><th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {items.map(e => (
                <tr key={e.id}>
                  <td><strong>{e.name}</strong></td>
                  <td>{e.event_type}</td>
                  <td>{new Date(e.event_date).toLocaleDateString('en-IN')}</td>
                  <td>{e.venue}, {e.city}</td>
                  <td>{e.guest_count}</td>
                  <td>{fmt(e.budget)}</td>
                  <td><span className={`badge ${e.status.toLowerCase().replace(' ', '-')}`}>{e.status}</span></td>
                  <td className="actions">
                    <button className="btn btn-sm btn-secondary" onClick={() => openEdit(e)}>Edit</button>
                    <button className="btn btn-sm btn-danger" onClick={() => remove(e.id)}>Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <h2>{editId ? 'Edit Event' : 'New Event'}</h2>
            <div className="form-group">
              <label>Event Name</label>
              <input value={form.name} onChange={e => set('name', e.target.value)} placeholder="e.g. Sharma Wedding" />
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Event Type</label>
                <select value={form.event_type} onChange={e => set('event_type', e.target.value)}>
                  {EVENT_TYPES.map(t => <option key={t}>{t}</option>)}
                </select>
              </div>
              <div className="form-group">
                <label>Status</label>
                <select value={form.status} onChange={e => set('status', e.target.value)}>
                  {STATUSES.map(s => <option key={s}>{s}</option>)}
                </select>
              </div>
            </div>
            <div className="form-group">
              <label>Date & Time</label>
              <input type="datetime-local" value={form.event_date} onChange={e => set('event_date', e.target.value)} />
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Venue</label>
                <input value={form.venue} onChange={e => set('venue', e.target.value)} placeholder="Venue name" />
              </div>
              <div className="form-group">
                <label>City</label>
                <input value={form.city} onChange={e => set('city', e.target.value)} placeholder="City" />
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Guest Count</label>
                <input type="number" value={form.guest_count} onChange={e => set('guest_count', e.target.value)} />
              </div>
              <div className="form-group">
                <label>Budget (INR)</label>
                <input type="number" value={form.budget} onChange={e => set('budget', e.target.value)} />
              </div>
            </div>
            <div className="form-group">
              <label>Description</label>
              <textarea rows="3" value={form.description || ''} onChange={e => set('description', e.target.value)} />
            </div>
            <div className="form-actions">
              <button className="btn btn-secondary" onClick={() => setShowModal(false)}>Cancel</button>
              <button className="btn btn-primary" onClick={save}>Save Event</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
