import { useState, useEffect } from 'react';
import { getBids, createBid, updateBid, deleteBid, getEvents, getVendors } from '../services/api';
import { useToast } from '../components/Toast';

const BID_STATUSES = ['Pending', 'Accepted', 'Rejected', 'Negotiating'];
const BID_STEPS = ['Pending', 'Negotiating', 'Accepted'];

const fmt = (n) =>
  new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0,
  }).format(n);

const empty = {
  event_id: '',
  vendor_id: '',
  bid_amount: 0,
  description: '',
  status: 'Pending',
  notes: '',
};

function BidFlowIndicator({ status }) {
  const rejected = status === 'Rejected';
  return (
    <div className="bid-flow">
      {rejected ? (
        <span className="step" style={{ background: '#fce4ec', color: '#c62828' }}>
          Rejected
        </span>
      ) : (
        BID_STEPS.map((step, i) => (
          <span key={step}>
            {i > 0 && <span className="arrow"> &rarr; </span>}
            <span className={`step ${step === status ? 'active' : ''}`}>{step}</span>
          </span>
        ))
      )}
    </div>
  );
}

export default function Bids() {
  const [items, setItems] = useState([]);
  const [events, setEvents] = useState([]);
  const [vendors, setVendors] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ ...empty });
  const [editId, setEditId] = useState(null);
  const [filterStatus, setFilterStatus] = useState('');
  const [filterEvent, setFilterEvent] = useState('');
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(true);
  const toast = useToast();

  const load = () => {
    setLoading(true);
    const params = {};
    if (filterStatus) params.status = filterStatus;
    if (filterEvent) params.event_id = filterEvent;
    getBids(params)
      .then((r) => setItems(r.data))
      .catch(() => toast('Failed to load bids', 'error'))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
    getEvents()
      .then((r) => setEvents(r.data))
      .catch(() => {});
    getVendors()
      .then((r) => setVendors(r.data))
      .catch(() => {});
  }, []);

  useEffect(() => {
    load();
  }, [filterStatus, filterEvent]);

  const openNew = () => {
    setForm({ ...empty });
    setEditId(null);
    setErrors({});
    setShowModal(true);
  };
  const openEdit = (item) => {
    setForm({ ...item });
    setEditId(item.id);
    setErrors({});
    setShowModal(true);
  };

  const validate = () => {
    const e = {};
    if (!editId && !form.event_id) e.event_id = 'Select an event';
    if (!editId && !form.vendor_id) e.vendor_id = 'Select a vendor';
    if (Number(form.bid_amount) <= 0) e.bid_amount = 'Bid amount must be greater than 0';
    setErrors(e);
    return Object.keys(e).length === 0;
  };

  const save = async () => {
    if (!validate()) return;
    try {
      const payload = {
        ...form,
        bid_amount: Number(form.bid_amount),
        event_id: Number(form.event_id),
        vendor_id: Number(form.vendor_id),
      };
      if (editId) {
        const { event_id, vendor_id, ...updatePayload } = payload;
        await updateBid(editId, updatePayload);
      } else {
        await createBid(payload);
      }
      setShowModal(false);
      toast(editId ? 'Bid updated successfully' : 'Bid submitted successfully');
      load();
    } catch {
      toast('Failed to save bid', 'error');
    }
  };

  const remove = async (id) => {
    if (!confirm('Delete this bid?')) return;
    try {
      await deleteBid(id);
      toast('Bid deleted');
      load();
    } catch {
      toast('Failed to delete bid', 'error');
    }
  };

  const quickStatus = async (id, status) => {
    try {
      await updateBid(id, { status });
      toast(
        status === 'Accepted'
          ? 'Bid accepted! Cost entry created.'
          : `Bid ${status.toLowerCase()}.`,
      );
      load();
    } catch {
      toast('Failed to update bid status', 'error');
    }
  };

  const set = (k, v) => {
    setForm((f) => ({ ...f, [k]: v }));
    setErrors((e) => ({ ...e, [k]: undefined }));
  };

  const totalBidValue = items.reduce((s, b) => s + b.bid_amount, 0);
  const acceptedValue = items
    .filter((b) => b.status === 'Accepted')
    .reduce((s, b) => s + b.bid_amount, 0);

  if (loading) return <div className="spinner" />;

  return (
    <div>
      <div className="page-header">
        <h1>Biddings Management</h1>
        <div style={{ display: 'flex', gap: 12 }}>
          <select
            className="btn btn-secondary"
            value={filterEvent}
            onChange={(e) => setFilterEvent(e.target.value)}
          >
            <option value="">All Events</option>
            {events.map((ev) => (
              <option key={ev.id} value={ev.id}>
                {ev.name}
              </option>
            ))}
          </select>
          <select
            className="btn btn-secondary"
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
          >
            <option value="">All Statuses</option>
            {BID_STATUSES.map((s) => (
              <option key={s}>{s}</option>
            ))}
          </select>
          <button className="btn btn-primary" onClick={openNew}>
            + New Bid
          </button>
        </div>
      </div>

      {items.length > 0 && (
        <div className="stats-grid" style={{ gridTemplateColumns: 'repeat(3, 1fr)' }}>
          <div className="stat-card">
            <div className="label">Total Bid Value</div>
            <div className="value blue">{fmt(totalBidValue)}</div>
          </div>
          <div className="stat-card">
            <div className="label">Accepted Value</div>
            <div className="value green">{fmt(acceptedValue)}</div>
          </div>
          <div className="stat-card">
            <div className="label">Bids Count</div>
            <div className="value">
              {items.length}{' '}
              <span style={{ fontSize: 14, color: '#888' }}>
                ({items.filter((b) => b.status === 'Pending').length} pending)
              </span>
            </div>
          </div>
        </div>
      )}

      <div className="table-container">
        {items.length === 0 ? (
          <div className="empty-state">
            <p>No bids yet. Create your first bid!</p>
          </div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Event</th>
                <th>Vendor</th>
                <th>Amount</th>
                <th>Description</th>
                <th>Flow</th>
                <th>Submitted</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {items.map((b) => (
                <tr key={b.id}>
                  <td>
                    <strong>{b.event_name}</strong>
                  </td>
                  <td>{b.vendor_name}</td>
                  <td>{fmt(b.bid_amount)}</td>
                  <td className="desc-cell">{b.description || '-'}</td>
                  <td>
                    <BidFlowIndicator status={b.status} />
                  </td>
                  <td>
                    {b.submitted_at ? new Date(b.submitted_at).toLocaleDateString('en-IN') : '-'}
                  </td>
                  <td className="actions">
                    {b.status === 'Pending' && (
                      <>
                        <button
                          className="btn btn-sm btn-success"
                          onClick={() => quickStatus(b.id, 'Accepted')}
                        >
                          Accept
                        </button>
                        <button
                          className="btn btn-sm btn-danger"
                          onClick={() => quickStatus(b.id, 'Rejected')}
                        >
                          Reject
                        </button>
                      </>
                    )}
                    {b.status === 'Negotiating' && (
                      <button
                        className="btn btn-sm btn-success"
                        onClick={() => quickStatus(b.id, 'Accepted')}
                      >
                        Accept
                      </button>
                    )}
                    <button className="btn btn-sm btn-secondary" onClick={() => openEdit(b)}>
                      Edit
                    </button>
                    <button className="btn btn-sm btn-danger" onClick={() => remove(b.id)}>
                      Del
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
            <h2>{editId ? 'Edit Bid' : 'New Bid'}</h2>
            {!editId && (
              <div className="form-row">
                <div className="form-group">
                  <label>Event *</label>
                  <select
                    className={errors.event_id ? 'invalid' : ''}
                    value={form.event_id}
                    onChange={(e) => set('event_id', e.target.value)}
                  >
                    <option value="">Select Event</option>
                    {events.map((ev) => (
                      <option key={ev.id} value={ev.id}>
                        {ev.name}
                      </option>
                    ))}
                  </select>
                  {errors.event_id && <div className="form-error">{errors.event_id}</div>}
                </div>
                <div className="form-group">
                  <label>Vendor *</label>
                  <select
                    className={errors.vendor_id ? 'invalid' : ''}
                    value={form.vendor_id}
                    onChange={(e) => set('vendor_id', e.target.value)}
                  >
                    <option value="">Select Vendor</option>
                    {vendors.map((v) => (
                      <option key={v.id} value={v.id}>
                        {v.name} ({v.category})
                      </option>
                    ))}
                  </select>
                  {errors.vendor_id && <div className="form-error">{errors.vendor_id}</div>}
                </div>
              </div>
            )}
            <div className="form-row">
              <div className="form-group">
                <label>Bid Amount (INR) *</label>
                <input
                  className={errors.bid_amount ? 'invalid' : ''}
                  type="number"
                  min="0"
                  value={form.bid_amount}
                  onChange={(e) => set('bid_amount', e.target.value)}
                />
                {errors.bid_amount && <div className="form-error">{errors.bid_amount}</div>}
              </div>
              <div className="form-group">
                <label>Status</label>
                <select value={form.status} onChange={(e) => set('status', e.target.value)}>
                  {BID_STATUSES.map((s) => (
                    <option key={s}>{s}</option>
                  ))}
                </select>
              </div>
            </div>
            <div className="form-group">
              <label>Description</label>
              <textarea
                rows="2"
                value={form.description || ''}
                onChange={(e) => set('description', e.target.value)}
                placeholder="What does this bid cover?"
              />
            </div>
            <div className="form-group">
              <label>Notes</label>
              <textarea
                rows="2"
                value={form.notes || ''}
                onChange={(e) => set('notes', e.target.value)}
                placeholder="Internal notes..."
              />
            </div>
            <div className="form-actions">
              <button className="btn btn-secondary" onClick={() => setShowModal(false)}>
                Cancel
              </button>
              <button className="btn btn-primary" onClick={save}>
                Save Bid
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
