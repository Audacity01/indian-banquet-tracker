import { useCallback, useState } from 'react';
import ErrorState from '../components/ErrorState';
import ListFooter from '../components/ListFooter';
import Spinner from '../components/Spinner';
import { BID_FLOW } from '../constants';
import { useMeta } from '../context/meta';
import { useToast } from '../context/toast';
import { useApiData } from '../hooks/useApiData';
import {
  createBid,
  deleteBid,
  errorMessage,
  getAllEvents,
  getAllVendors,
  getBids,
  updateBid,
} from '../services/api';
import { formatINR } from '../utils/format';
import { validateBid } from '../utils/validation';

const empty = {
  event_id: '',
  vendor_id: '',
  bid_amount: '',
  description: '',
  status: 'Pending',
  notes: '',
};

function BidFlow({ status }) {
  if (status === 'Rejected') {
    return (
      <div className="bid-flow">
        <span className="step rejected">Rejected</span>
      </div>
    );
  }
  return (
    <div className="bid-flow">
      {BID_FLOW.map((step, i) => (
        <span key={step}>
          {i > 0 && <span className="arrow"> → </span>}
          <span className={`step ${step === status ? 'active' : ''}`}>{step}</span>
        </span>
      ))}
    </div>
  );
}

export default function Bids() {
  const { bid_statuses: statuses } = useMeta();
  const toast = useToast();
  const [filterStatus, setFilterStatus] = useState('');
  const [filterEvent, setFilterEvent] = useState('');
  const fetchBids = useCallback(() => {
    const params = {};
    if (filterStatus) params.status = filterStatus;
    if (filterEvent) params.event_id = filterEvent;
    return getBids(params);
  }, [filterStatus, filterEvent]);
  const { data, error, reload } = useApiData(fetchBids);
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
    setForm({ ...item });
    setEditId(item.id);
    setErrors({});
    setShowModal(true);
  };

  const save = async () => {
    const found = validateBid(form, { isEdit: Boolean(editId) });
    setErrors(found);
    if (Object.keys(found).length) return;
    const changes = {
      bid_amount: Number(form.bid_amount),
      description: form.description,
      status: form.status,
      notes: form.notes,
    };
    try {
      if (editId) {
        await updateBid(editId, changes);
      } else {
        await createBid({
          ...changes,
          event_id: Number(form.event_id),
          vendor_id: Number(form.vendor_id),
        });
      }
      setShowModal(false);
      toast(editId ? 'Bid updated' : 'Bid submitted');
      reload();
    } catch (err) {
      toast(errorMessage(err, 'Failed to save bid'), 'error');
    }
  };

  const remove = async (id) => {
    if (!confirm('Delete this bid? If it was accepted, its cost is removed too.')) return;
    try {
      await deleteBid(id);
      toast('Bid deleted');
      reload();
    } catch (err) {
      toast(errorMessage(err, 'Failed to delete bid'), 'error');
    }
  };

  const changeStatus = async (id, status) => {
    try {
      await updateBid(id, { status });
      toast(
        status === 'Accepted' ? 'Bid accepted: cost entry created' : `Bid ${status.toLowerCase()}`,
      );
      reload();
    } catch (err) {
      toast(errorMessage(err, 'Failed to update bid status'), 'error');
    }
  };

  const set = (key, value) => {
    setForm((f) => ({ ...f, [key]: value }));
    setErrors((e) => ({ ...e, [key]: undefined }));
  };

  if (error) return <ErrorState message="Could not load bids." onRetry={reload} />;
  if (!data) return <Spinner />;

  const items = data.items;
  const totalBidValue = items.reduce((sum, b) => sum + b.bid_amount, 0);
  const acceptedValue = items
    .filter((b) => b.status === 'Accepted')
    .reduce((sum, b) => sum + b.bid_amount, 0);
  const pendingCount = items.filter((b) => b.status === 'Pending').length;

  return (
    <div>
      <div className="page-header">
        <h1>Biddings Management</h1>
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
            aria-label="Filter by status"
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
          >
            <option value="">All Statuses</option>
            {statuses.map((s) => (
              <option key={s}>{s}</option>
            ))}
          </select>
          <button className="btn btn-primary" onClick={openNew}>
            + New Bid
          </button>
        </div>
      </div>

      {items.length > 0 && (
        <div className="stats-grid stats-grid-3">
          <div className="stat-card">
            <div className="label">Total Bid Value</div>
            <div className="value blue">{formatINR(totalBidValue)}</div>
          </div>
          <div className="stat-card">
            <div className="label">Accepted Value</div>
            <div className="value green">{formatINR(acceptedValue)}</div>
          </div>
          <div className="stat-card">
            <div className="label">Bids</div>
            <div className="value">
              {items.length} <span className="muted">({pendingCount} pending)</span>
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
                  <td>{formatINR(b.bid_amount)}</td>
                  <td className="desc-cell">{b.description || '-'}</td>
                  <td>
                    <BidFlow status={b.status} />
                  </td>
                  <td className="actions">
                    {(b.status === 'Pending' || b.status === 'Negotiating') && (
                      <button
                        className="btn btn-sm btn-success"
                        onClick={() => changeStatus(b.id, 'Accepted')}
                      >
                        Accept
                      </button>
                    )}
                    {(b.status === 'Pending' || b.status === 'Negotiating') && (
                      <button
                        className="btn btn-sm btn-danger"
                        onClick={() => changeStatus(b.id, 'Rejected')}
                      >
                        Reject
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
      <ListFooter shown={items.length} total={data.total} />

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div
            className="modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="bid-modal-title"
            onClick={(e) => e.stopPropagation()}
          >
            <h2 id="bid-modal-title">{editId ? 'Edit Bid' : 'New Bid'}</h2>
            {!editId && (
              <div className="form-row">
                <div className="form-group">
                  <label htmlFor="bid-event">Event *</label>
                  <select
                    id="bid-event"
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
                  <label htmlFor="bid-vendor">Vendor *</label>
                  <select
                    id="bid-vendor"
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
                <label htmlFor="bid-amount">Bid Amount (INR) *</label>
                <input
                  id="bid-amount"
                  className={errors.bid_amount ? 'invalid' : ''}
                  type="number"
                  min="0"
                  value={form.bid_amount}
                  onChange={(e) => set('bid_amount', e.target.value)}
                />
                {errors.bid_amount && <div className="form-error">{errors.bid_amount}</div>}
              </div>
              <div className="form-group">
                <label htmlFor="bid-status">Status</label>
                <select
                  id="bid-status"
                  value={form.status}
                  onChange={(e) => set('status', e.target.value)}
                >
                  {statuses.map((s) => (
                    <option key={s}>{s}</option>
                  ))}
                </select>
              </div>
            </div>
            <div className="form-group">
              <label htmlFor="bid-description">Description</label>
              <textarea
                id="bid-description"
                rows="2"
                value={form.description || ''}
                onChange={(e) => set('description', e.target.value)}
                placeholder="What does this bid cover?"
              />
            </div>
            <div className="form-group">
              <label htmlFor="bid-notes">Notes</label>
              <textarea
                id="bid-notes"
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
