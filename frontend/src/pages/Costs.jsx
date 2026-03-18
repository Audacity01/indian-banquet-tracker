import { useState, useEffect } from 'react';
import { getCosts, createCost, updateCost, deleteCost, getEvents, getVendors } from '../services/api';

const CATEGORIES = ['Catering', 'Decoration', 'Venue', 'Entertainment', 'Photography', 'Transportation', 'Florist', 'Lighting', 'Miscellaneous'];

const fmt = (n) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(n);

const empty = { event_id: '', vendor_id: '', category: 'Catering', description: '', estimated_amount: 0, actual_amount: 0, is_paid: 0, payment_date: '' };

export default function Costs() {
  const [items, setItems] = useState([]);
  const [events, setEvents] = useState([]);
  const [vendors, setVendors] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ ...empty });
  const [editId, setEditId] = useState(null);
  const [filterEvent, setFilterEvent] = useState('');

  const load = () => {
    const params = filterEvent ? { event_id: filterEvent } : {};
    getCosts(params).then(r => setItems(r.data)).catch(() => {});
  };

  useEffect(() => {
    load();
    getEvents().then(r => setEvents(r.data)).catch(() => {});
    getVendors().then(r => setVendors(r.data)).catch(() => {});
  }, []);

  useEffect(() => { load(); }, [filterEvent]);

  const openNew = () => { setForm({ ...empty }); setEditId(null); setShowModal(true); };
  const openEdit = (item) => {
    setForm({ ...item, payment_date: item.payment_date?.slice(0, 16) || '' });
    setEditId(item.id);
    setShowModal(true);
  };

  const save = async () => {
    const payload = {
      ...form,
      event_id: Number(form.event_id),
      vendor_id: form.vendor_id ? Number(form.vendor_id) : null,
      estimated_amount: Number(form.estimated_amount),
      actual_amount: Number(form.actual_amount),
      is_paid: Number(form.is_paid),
      payment_date: form.payment_date || null,
    };
    if (editId) {
      const { event_id, ...updatePayload } = payload;
      await updateCost(editId, updatePayload);
    } else {
      await createCost(payload);
    }
    setShowModal(false);
    load();
  };

  const remove = async (id) => {
    if (!confirm('Delete this cost?')) return;
    await deleteCost(id);
    load();
  };

  const set = (k, v) => setForm(f => ({ ...f, [k]: v }));

  const totalEstimated = items.reduce((s, c) => s + c.estimated_amount, 0);
  const totalActual = items.reduce((s, c) => s + c.actual_amount, 0);
  const variance = totalActual - totalEstimated;

  return (
    <div>
      <div className="page-header">
        <h1>Cost Management</h1>
        <div style={{ display: 'flex', gap: 12 }}>
          <select className="btn btn-secondary" value={filterEvent} onChange={e => setFilterEvent(e.target.value)}>
            <option value="">All Events</option>
            {events.map(ev => <option key={ev.id} value={ev.id}>{ev.name}</option>)}
          </select>
          <button className="btn btn-primary" onClick={openNew}>+ New Cost</button>
        </div>
      </div>

      {items.length > 0 && (
        <div className="stats-grid" style={{ gridTemplateColumns: 'repeat(3, 1fr)' }}>
          <div className="stat-card">
            <div className="label">Total Estimated</div>
            <div className="value blue">{fmt(totalEstimated)}</div>
          </div>
          <div className="stat-card">
            <div className="label">Total Actual</div>
            <div className="value">{fmt(totalActual)}</div>
          </div>
          <div className="stat-card">
            <div className="label">Variance</div>
            <div className={`value ${variance > 0 ? 'red' : 'green'}`}>{fmt(variance)}</div>
          </div>
        </div>
      )}

      <div className="table-container">
        {items.length === 0 ? (
          <div className="empty-state"><p>No costs recorded yet.</p></div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Event</th><th>Vendor</th><th>Category</th><th>Estimated</th><th>Actual</th><th>Paid</th><th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {items.map(c => (
                <tr key={c.id}>
                  <td><strong>{c.event_name}</strong></td>
                  <td>{c.vendor_name || '-'}</td>
                  <td><span className="badge planning">{c.category}</span></td>
                  <td>{fmt(c.estimated_amount)}</td>
                  <td>{fmt(c.actual_amount)}</td>
                  <td><span className={`badge ${c.is_paid ? 'accepted' : 'pending'}`}>{c.is_paid ? 'Paid' : 'Unpaid'}</span></td>
                  <td className="actions">
                    <button className="btn btn-sm btn-secondary" onClick={() => openEdit(c)}>Edit</button>
                    <button className="btn btn-sm btn-danger" onClick={() => remove(c.id)}>Delete</button>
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
            <h2>{editId ? 'Edit Cost' : 'New Cost'}</h2>
            {!editId && (
              <div className="form-group">
                <label>Event</label>
                <select value={form.event_id} onChange={e => set('event_id', e.target.value)}>
                  <option value="">Select Event</option>
                  {events.map(ev => <option key={ev.id} value={ev.id}>{ev.name}</option>)}
                </select>
              </div>
            )}
            <div className="form-row">
              <div className="form-group">
                <label>Vendor (Optional)</label>
                <select value={form.vendor_id || ''} onChange={e => set('vendor_id', e.target.value)}>
                  <option value="">No vendor</option>
                  {vendors.map(v => <option key={v.id} value={v.id}>{v.name}</option>)}
                </select>
              </div>
              <div className="form-group">
                <label>Category</label>
                <select value={form.category} onChange={e => set('category', e.target.value)}>
                  {CATEGORIES.map(c => <option key={c}>{c}</option>)}
                </select>
              </div>
            </div>
            <div className="form-group">
              <label>Description</label>
              <input value={form.description || ''} onChange={e => set('description', e.target.value)} />
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Estimated Amount (INR)</label>
                <input type="number" value={form.estimated_amount} onChange={e => set('estimated_amount', e.target.value)} />
              </div>
              <div className="form-group">
                <label>Actual Amount (INR)</label>
                <input type="number" value={form.actual_amount} onChange={e => set('actual_amount', e.target.value)} />
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Payment Status</label>
                <select value={form.is_paid} onChange={e => set('is_paid', e.target.value)}>
                  <option value={0}>Unpaid</option>
                  <option value={1}>Paid</option>
                </select>
              </div>
              <div className="form-group">
                <label>Payment Date</label>
                <input type="datetime-local" value={form.payment_date || ''} onChange={e => set('payment_date', e.target.value)} />
              </div>
            </div>
            <div className="form-actions">
              <button className="btn btn-secondary" onClick={() => setShowModal(false)}>Cancel</button>
              <button className="btn btn-primary" onClick={save}>Save Cost</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
