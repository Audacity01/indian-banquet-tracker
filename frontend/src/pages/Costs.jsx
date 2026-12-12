import { useCallback, useState } from 'react';
import ErrorState from '../components/ErrorState';
import ListFooter from '../components/ListFooter';
import Spinner from '../components/Spinner';
import { useMeta } from '../context/meta';
import { useToast } from '../context/toast';
import { useApiData } from '../hooks/useApiData';
import {
  createCost,
  deleteCost,
  errorMessage,
  getAllEvents,
  getAllVendors,
  getCosts,
  updateCost,
} from '../services/api';
import { formatINR, toDateTimeInput } from '../utils/format';
import { validateCost } from '../utils/validation';

const empty = {
  event_id: '',
  vendor_id: '',
  category: 'Catering',
  description: '',
  estimated_amount: '',
  actual_amount: '',
  is_paid: false,
  payment_date: '',
};

const sum = (rows, field) => rows.reduce((total, row) => total + row[field], 0);

export default function Costs() {
  const { categories } = useMeta();
  const toast = useToast();
  const [filterEvent, setFilterEvent] = useState('');
  const [filterPaid, setFilterPaid] = useState('');
  const fetchCosts = useCallback(() => {
    const params = {};
    if (filterEvent) params.event_id = filterEvent;
    if (filterPaid) params.is_paid = filterPaid;
    return getCosts(params);
  }, [filterEvent, filterPaid]);
  const { data, error, reload } = useApiData(fetchCosts);
  const { data: events = [] } = useApiData(getAllEvents);
  const { data: vendors = [] } = useApiData(getAllVendors);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ ...empty });
  const [editId, setEditId] = useState(null);
  const [errors, setErrors] = useState({});

  const openNew = () => {
    setForm({ ...empty });
    setEditId(null);
    setErrors({});
    setShowModal(true);
  };
  const openEdit = (item) => {
    setForm({
      ...item,
      vendor_id: item.vendor_id ?? '',
      payment_date: toDateTimeInput(item.payment_date),
    });
    setEditId(item.id);
    setErrors({});
    setShowModal(true);
  };

  const save = async () => {
    const found = validateCost(form, { isEdit: Boolean(editId) });
    setErrors(found);
    if (Object.keys(found).length) return;
    const changes = {
      vendor_id: form.vendor_id ? Number(form.vendor_id) : null,
      category: form.category,
      description: form.description,
      estimated_amount: Number(form.estimated_amount || 0),
      actual_amount: Number(form.actual_amount || 0),
      is_paid: form.is_paid,
      payment_date: form.payment_date || null,
    };
    try {
      if (editId) await updateCost(editId, changes);
      else await createCost({ ...changes, event_id: Number(form.event_id) });
      setShowModal(false);
      toast(editId ? 'Cost updated' : 'Cost added');
      reload();
    } catch (err) {
      toast(errorMessage(err, 'Failed to save cost'), 'error');
    }
  };

  const remove = async (id) => {
    if (!confirm('Delete this cost entry?')) return;
    try {
      await deleteCost(id);
      toast('Cost deleted');
      reload();
    } catch (err) {
      toast(errorMessage(err, 'Failed to delete cost'), 'error');
    }
  };

  const markPaid = async (cost) => {
    try {
      await updateCost(cost.id, { is_paid: true });
      toast('Marked as paid');
      reload();
    } catch (err) {
      toast(errorMessage(err, 'Failed to update payment'), 'error');
    }
  };

  const set = (key, value) => {
    setForm((f) => ({ ...f, [key]: value }));
    setErrors((e) => ({ ...e, [key]: undefined }));
  };

  if (error && !data) return <ErrorState message="Could not load costs." onRetry={reload} />;
  if (!data) return <Spinner />;

  const items = data.items;
  const totalEstimated = sum(items, 'estimated_amount');
  const totalActual = sum(items, 'actual_amount');
  const totalPaid = sum(
    items.filter((c) => c.is_paid),
    'actual_amount',
  );
  const totalUnpaid = sum(
    items.filter((c) => !c.is_paid),
    'actual_amount',
  );
  const variance = totalActual - totalEstimated;

  return (
    <div>
      <div className="page-header">
        <h1>Cost Management</h1>
        <div className="toolbar">
          <select
            className="btn btn-secondary"
            aria-label="Filter by event"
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
            aria-label="Filter by payment"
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
        <div className="stats-grid stats-grid-4">
          <div className="stat-card">
            <div className="label">Total Estimated</div>
            <div className="value blue">{formatINR(totalEstimated)}</div>
          </div>
          <div className="stat-card">
            <div className="label">Total Actual</div>
            <div className="value">{formatINR(totalActual)}</div>
          </div>
          <div className="stat-card">
            <div className="label">Variance</div>
            <div className={`value ${variance > 0 ? 'red' : 'green'}`}>
              {variance > 0 ? '+' : ''}
              {formatINR(variance)}
            </div>
          </div>
          <div className="stat-card">
            <div className="label">Paid / Unpaid</div>
            <div className="value green">
              {formatINR(totalPaid)} <span className="muted">/</span>{' '}
              <span className="red">{formatINR(totalUnpaid)}</span>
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
                  <td>{formatINR(c.estimated_amount)}</td>
                  <td>{formatINR(c.actual_amount)}</td>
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
                    {c.bid_id ? (
                      <span
                        className="hint"
                        title="Created by an accepted bid: change the bid instead"
                      >
                        from bid
                      </span>
                    ) : (
                      <button className="btn btn-sm btn-danger" onClick={() => remove(c.id)}>
                        Del
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
      <ListFooter shown={items.length} total={data.total} />

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div
            className="modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="cost-modal-title"
            onClick={(e) => e.stopPropagation()}
          >
            <h2 id="cost-modal-title">{editId ? 'Edit Cost' : 'New Cost'}</h2>
            {!editId && (
              <div className="form-group">
                <label htmlFor="cost-event">Event *</label>
                <select
                  id="cost-event"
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
                <label htmlFor="cost-vendor">Vendor (optional)</label>
                <select
                  id="cost-vendor"
                  value={form.vendor_id}
                  disabled={Boolean(form.bid_id)}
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
                <label htmlFor="cost-category">Category *</label>
                <select
                  id="cost-category"
                  className={errors.category ? 'invalid' : ''}
                  value={form.category}
                  onChange={(e) => set('category', e.target.value)}
                >
                  {categories.map((c) => (
                    <option key={c}>{c}</option>
                  ))}
                </select>
              </div>
            </div>
            <div className="form-group">
              <label htmlFor="cost-description">Description</label>
              <input
                id="cost-description"
                value={form.description || ''}
                onChange={(e) => set('description', e.target.value)}
                placeholder="What is this cost for?"
              />
            </div>
            <div className="form-row">
              <div className="form-group">
                <label htmlFor="cost-estimated">Estimated Amount (INR)</label>
                <input
                  id="cost-estimated"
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
                <label htmlFor="cost-actual">Actual Amount (INR)</label>
                <input
                  id="cost-actual"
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
                <label htmlFor="cost-paid">Payment Status</label>
                <select
                  id="cost-paid"
                  value={String(form.is_paid)}
                  onChange={(e) => set('is_paid', e.target.value === 'true')}
                >
                  <option value="false">Unpaid</option>
                  <option value="true">Paid</option>
                </select>
              </div>
              <div className="form-group">
                <label htmlFor="cost-payment-date">Payment Date</label>
                <input
                  id="cost-payment-date"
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
