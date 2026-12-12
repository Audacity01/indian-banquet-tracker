import { useState, useEffect } from 'react';
import {
  getCosts,
  createCost,
  updateCost,
  deleteCost,
  getEvents,
  getVendors,
} from '../services/api';
import { useToast } from '../components/Toast';

const CATEGORIES = [
  'Catering',
  'Decoration',
  'Venue',
  'Entertainment',
  'Photography',
  'Transportation',
  'Florist',
  'Lighting',
  'Other',
];

const fmt = (n) =>
  new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0,
  }).format(n);

const empty = {
  event_id: '',
  vendor_id: '',
  category: 'Catering',
  description: '',
  estimated_amount: 0,
  actual_amount: 0,
  is_paid: false,
  payment_date: '',
};

export default function Costs() {
  const [items, setItems] = useState([]);
  const [events, setEvents] = useState([]);
  const [vendors, setVendors] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ ...empty });
  const [editId, setEditId] = useState(null);
  const [filterEvent, setFilterEvent] = useState('');
  const [filterPaid, setFilterPaid] = useState('');
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(true);
  const toast = useToast();

  const load = () => {
    setLoading(true);
    const params = {};
    if (filterEvent) params.event_id = filterEvent;
    if (filterPaid !== '') params.is_paid = filterPaid;
    getCosts(params)
      .then((r) => setItems(r.data))
      .catch(() => toast('Failed to load costs', 'error'))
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
  }, [filterEvent, filterPaid]);

  const openNew = () => {
    setForm({ ...empty });
    setEditId(null);
    setErrors({});
    setShowModal(true);
  };
  const openEdit = (item) => {
    setForm({ ...item, payment_date: item.payment_date?.slice(0, 16) || '' });
    setEditId(item.id);
    setErrors({});
    setShowModal(true);
  };

  const validate = () => {
    const e = {};
    if (!editId && !form.event_id) e.event_id = 'Select an event';
    if (!form.category) e.category = 'Category is required';
    if (Number(form.estimated_amount) < 0) e.estimated_amount = 'Cannot be negative';
    if (Number(form.actual_amount) < 0) e.actual_amount = 'Cannot be negative';
    setErrors(e);
    return Object.keys(e).length === 0;
  };

  const save = async () => {
    if (!validate()) return;
    try {
      const payload = {
        ...form,
        event_id: Number(form.event_id),
        vendor_id: form.vendor_id ? Number(form.vendor_id) : null,
        estimated_amount: Number(form.estimated_amount),
        actual_amount: Number(form.actual_amount),
        is_paid: form.is_paid === true || form.is_paid === 'true',
        payment_date: form.payment_date || null,
      };
      if (editId) {
        const { event_id, ...updatePayload } = payload;
        await updateCost(editId, updatePayload);
      } else {
        await createCost(payload);
      }
      setShowModal(false);
      toast(editId ? 'Cost updated successfully' : 'Cost added successfully');
      load();
    } catch {
      toast('Failed to save cost', 'error');
    }
  };

  const remove = async (id) => {
    if (!confirm('Delete this cost entry?')) return;
    try {
      await deleteCost(id);
      toast('Cost deleted');
      load();
    } catch {
      toast('Failed to delete cost', 'error');
    }
  };

  const markPaid = async (cost) => {
    try {
      await updateCost(cost.id, { is_paid: true });
      toast('Marked as paid');
      load();
    } catch {
      toast('Failed to update payment', 'error');
    }
  };

  const set = (k, v) => {
    setForm((f) => ({ ...f, [k]: v }));
    setErrors((e) => ({ ...e, [k]: undefined }));
  };

  const totalEstimated = items.reduce((s, c) => s + c.estimated_amount, 0);
  const totalActual = items.reduce((s, c) => s + c.actual_amount, 0);
  const totalPaid = items.filter((c) => c.is_paid).reduce((s, c) => s + c.actual_amount, 0);
  const totalUnpaid = items.filter((c) => !c.is_paid).reduce((s, c) => s + c.actual_amount, 0);
  const variance = totalActual - totalEstimated;

  if (loading) return <div className="spinner" />;

  return (
    <div>
      <div className="page-header">
        <h1>Cost Management</h1>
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
            value={filterPaid}
            onChange={(e) => setFilterPaid(e.target.value)}
          >
            <option value="">All</option>
            <option value="true">Paid</option>
            <option value="false">Unpaid</option>
          </select>
          <button className="btn btn-primary" onClick={openNew}>
            + New Cost
          </button>
        </div>
      </div>

      {items.length > 0 && (
        <div className="stats-grid" style={{ gridTemplateColumns: 'repeat(4, 1fr)' }}>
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
            <div className={`value ${variance > 0 ? 'red' : 'green'}`}>
              {variance > 0 ? '+' : ''}
              {fmt(variance)}
            </div>
          </div>
          <div className="stat-card">
            <div className="label">Paid / Unpaid</div>
            <div className="value green">
              {fmt(totalPaid)} <span style={{ fontSize: 14, color: '#999' }}>/</span>{' '}
              <span className="red" style={{ fontSize: 20 }}>
                {fmt(totalUnpaid)}
              </span>
            </div>
          </div>
        </div>
      )}

      <div className="table-container">
        {items.length === 0 ? (
          <div className="empty-state">
            <p>No costs recorded yet.</p>
          </div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Event</th>
                <th>Vendor</th>
                <th>Category</th>
                <th>Description</th>
                <th>Estimated</th>
                <th>Actual</th>
                <th>Paid</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {items.map((c) => (
                <tr key={c.id}>
                  <td>
                    <strong>{c.event_name}</strong>
                  </td>
                  <td>{c.vendor_name || '-'}</td>
                  <td>
                    <span className="badge planning">{c.category}</span>
                  </td>
                  <td className="desc-cell">{c.description || '-'}</td>
                  <td>{fmt(c.estimated_amount)}</td>
                  <td>{fmt(c.actual_amount)}</td>
                  <td>
                    {c.is_paid ? (
                      <span className="badge accepted">Paid</span>
                    ) : (
                      <button className="btn btn-sm btn-success" onClick={() => markPaid(c)}>
                        Mark Paid
                      </button>
                    )}
                  </td>
                  <td className="actions">
                    <button className="btn btn-sm btn-secondary" onClick={() => openEdit(c)}>
                      Edit
                    </button>
                    <button className="btn btn-sm btn-danger" onClick={() => remove(c.id)}>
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
            <h2>{editId ? 'Edit Cost' : 'New Cost'}</h2>
            {!editId && (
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
            )}
            <div className="form-row">
              <div className="form-group">
                <label>Vendor (Optional)</label>
                <select
                  value={form.vendor_id || ''}
                  onChange={(e) => set('vendor_id', e.target.value)}
                >
                  <option value="">No vendor</option>
                  {vendors.map((v) => (
                    <option key={v.id} value={v.id}>
                      {v.name} ({v.category})
                    </option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label>Category *</label>
                <select
                  className={errors.category ? 'invalid' : ''}
                  value={form.category}
                  onChange={(e) => set('category', e.target.value)}
                >
                  {CATEGORIES.map((c) => (
                    <option key={c}>{c}</option>
                  ))}
                </select>
              </div>
            </div>
            <div className="form-group">
              <label>Description</label>
              <input
                value={form.description || ''}
                onChange={(e) => set('description', e.target.value)}
                placeholder="What is this cost for?"
              />
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Estimated Amount (INR)</label>
                <input
                  className={errors.estimated_amount ? 'invalid' : ''}
                  type="number"
                  min="0"
                  value={form.estimated_amount}
                  onChange={(e) => set('estimated_amount', e.target.value)}
                />
                {errors.estimated_amount && (
                  <div className="form-error">{errors.estimated_amount}</div>
                )}
              </div>
              <div className="form-group">
                <label>Actual Amount (INR)</label>
                <input
                  className={errors.actual_amount ? 'invalid' : ''}
                  type="number"
                  min="0"
                  value={form.actual_amount}
                  onChange={(e) => set('actual_amount', e.target.value)}
                />
                {errors.actual_amount && <div className="form-error">{errors.actual_amount}</div>}
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Payment Status</label>
                <select
                  value={String(form.is_paid)}
                  onChange={(e) => set('is_paid', e.target.value === 'true')}
                >
                  <option value="false">Unpaid</option>
                  <option value="true">Paid</option>
                </select>
              </div>
              <div className="form-group">
                <label>Payment Date</label>
                <input
                  type="datetime-local"
                  value={form.payment_date || ''}
                  onChange={(e) => set('payment_date', e.target.value)}
                />
              </div>
            </div>
            <div className="form-actions">
              <button className="btn btn-secondary" onClick={() => setShowModal(false)}>
                Cancel
              </button>
              <button className="btn btn-primary" onClick={save}>
                Save Cost
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
