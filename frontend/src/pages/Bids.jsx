import { useState, useEffect } from 'react';
import { getBids, createBid, updateBid, deleteBid, getEvents, getVendors } from '../services/api';

const BID_STATUSES = ['Pending', 'Accepted', 'Rejected', 'Negotiating'];

const fmt = (n) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(n);

const empty = { event_id: '', vendor_id: '', bid_amount: 0, description: '', status: 'Pending', notes: '' };

export default function Bids() {
  const [items, setItems] = useState([]);
  const [events, setEvents] = useState([]);
  const [vendors, setVendors] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ ...empty });
  const [editId, setEditId] = useState(null);
  const [filterStatus, setFilterStatus] = useState('');

  const load = () => {
    const params = filterStatus ? { status: filterStatus } : {};
    getBids(params).then(r => setItems(r.data)).catch(() => {});
  };

  useEffect(() => {
    load();
    getEvents().then(r => setEvents(r.data)).catch(() => {});
    getVendors().then(r => setVendors(r.data)).catch(() => {});
  }, []);

  useEffect(() => { load(); }, [filterStatus]);

  const openNew = () => { setForm({ ...empty }); setEditId(null); setShowModal(true); };
  const openEdit = (item) => { setForm({ ...item }); setEditId(item.id); setShowModal(true); };

  const save = async () => {
    const payload = { ...form, bid_amount: Number(form.bid_amount), event_id: Number(form.event_id), vendor_id: Number(form.vendor_id) };
    if (editId) {
      const { event_id, vendor_id, ...updatePayload } = payload;
      await updateBid(editId, updatePayload);
    } else {
      await createBid(payload);
    }
    setShowModal(false);
    load();
  };

  const remove = async (id) => {
    if (!confirm('Delete this bid?')) return;
    await deleteBid(id);
    load();
  };

  const quickStatus = async (id, status) => {
    await updateBid(id, { status });
    load();
  };

  const set = (k, v) => setForm(f => ({ ...f, [k]: v }));

  return (
    <div>
      <div className="page-header">
        <h1>Biddings Management</h1>
        <div style={{ display: 'flex', gap: 12 }}>
          <select className="btn btn-secondary" value={filterStatus} onChange={e => setFilterStatus(e.target.value)}>
            <option value="">All Statuses</option>
            {BID_STATUSES.map(s => <option key={s}>{s}</option>)}
          </select>
          <button className="btn btn-primary" onClick={openNew}>+ New Bid</button>
        </div>
      </div>

      <div className="table-container">
        {items.length === 0 ? (
          <div className="empty-state"><p>No bids yet. Create your first bid!</p></div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Event</th><th>Vendor</th><th>Amount</th><th>Status</th><th>Submitted</th><th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {items.map(b => (
                <tr key={b.id}>
                  <td><strong>{b.event_name}</strong></td>
                  <td>{b.vendor_name}</td>
                  <td>{fmt(b.bid_amount)}</td>
                  <td><span className={`badge ${b.status.toLowerCase()}`}>{b.status}</span></td>
                  <td>{b.submitted_at ? new Date(b.submitted_at).toLocaleDateString('en-IN') : '-'}</td>
                  <td className="actions">
                    {b.status === 'Pending' && (
                      <>
                        <button className="btn btn-sm btn-success" onClick={() => quickStatus(b.id, 'Accepted')}>Accept</button>
                        <button className="btn btn-sm btn-danger" onClick={() => quickStatus(b.id, 'Rejected')}>Reject</button>
                      </>
                    )}
                    <button className="btn btn-sm btn-secondary" onClick={() => openEdit(b)}>Edit</button>
                    <button className="btn btn-sm btn-danger" onClick={() => remove(b.id)}>Delete</button>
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
            <h2>{editId ? 'Edit Bid' : 'New Bid'}</h2>
            {!editId && (
              <div className="form-row">
                <div className="form-group">
                  <label>Event</label>
                  <select value={form.event_id} onChange={e => set('event_id', e.target.value)}>
                    <option value="">Select Event</option>
                    {events.map(ev => <option key={ev.id} value={ev.id}>{ev.name}</option>)}
                  </select>
                </div>
                <div className="form-group">
                  <label>Vendor</label>
                  <select value={form.vendor_id} onChange={e => set('vendor_id', e.target.value)}>
                    <option value="">Select Vendor</option>
                    {vendors.map(v => <option key={v.id} value={v.id}>{v.name} ({v.category})</option>)}
                  </select>
                </div>
              </div>
            )}
            <div className="form-row">
              <div className="form-group">
                <label>Bid Amount (INR)</label>
                <input type="number" value={form.bid_amount} onChange={e => set('bid_amount', e.target.value)} />
              </div>
              <div className="form-group">
                <label>Status</label>
                <select value={form.status} onChange={e => set('status', e.target.value)}>
                  {BID_STATUSES.map(s => <option key={s}>{s}</option>)}
                </select>
              </div>
            </div>
            <div className="form-group">
              <label>Description</label>
              <textarea rows="2" value={form.description || ''} onChange={e => set('description', e.target.value)} />
            </div>
            <div className="form-group">
              <label>Notes</label>
              <textarea rows="2" value={form.notes || ''} onChange={e => set('notes', e.target.value)} />
            </div>
            <div className="form-actions">
              <button className="btn btn-secondary" onClick={() => setShowModal(false)}>Cancel</button>
              <button className="btn btn-primary" onClick={save}>Save Bid</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
