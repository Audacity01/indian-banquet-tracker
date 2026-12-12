import { useState } from 'react';
import ErrorState from '../components/ErrorState';
import ListFooter from '../components/ListFooter';
import Spinner from '../components/Spinner';
import { useMeta } from '../context/meta';
import { useToast } from '../context/toast';
import { useApiData } from '../hooks/useApiData';
import { createEvent, deleteEvent, errorMessage, getEvents, updateEvent } from '../services/api';
import { badgeClass, formatDate, formatINR, matches, toDateTimeInput } from '../utils/format';
import { validateEvent } from '../utils/validation';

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
  const { event_types: eventTypes, event_statuses: statuses } = useMeta();
  const toast = useToast();
  const { data, error, reload } = useApiData(getEvents);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ ...empty });
  const [editId, setEditId] = useState(null);
  const [search, setSearch] = useState('');
  const [errors, setErrors] = useState({});

  const openNew = () => {
    setForm({ ...empty });
    setEditId(null);
    setErrors({});
    setShowModal(true);
  };
  const openEdit = (item) => {
    setForm({ ...item, event_date: toDateTimeInput(item.event_date) });
    setEditId(item.id);
    setErrors({});
    setShowModal(true);
  };

  const save = async () => {
    const found = validateEvent(form);
    setErrors(found);
    if (Object.keys(found).length) return;
    const payload = {
      name: form.name,
      event_type: form.event_type,
      description: form.description,
      event_date: form.event_date,
      venue: form.venue,
      city: form.city,
      guest_count: Number(form.guest_count),
      budget: Number(form.budget),
      status: form.status,
    };
    try {
      if (editId) await updateEvent(editId, payload);
      else await createEvent(payload);
      setShowModal(false);
      toast(editId ? 'Event updated' : 'Event created');
      reload();
    } catch (err) {
      toast(errorMessage(err, 'Failed to save event'), 'error');
    }
  };

  const remove = async (id) => {
    if (!confirm('Delete this event? Its bids and costs will also be removed.')) return;
    try {
      await deleteEvent(id);
      toast('Event deleted');
      reload();
    } catch (err) {
      toast(errorMessage(err, 'Failed to delete event'), 'error');
    }
  };

  const set = (key, value) => {
    setForm((f) => ({ ...f, [key]: value }));
    setErrors((e) => ({ ...e, [key]: undefined }));
  };

  if (error && !data) return <ErrorState message="Could not load events." onRetry={reload} />;
  if (!data) return <Spinner />;

  const items = data.items;
  const filtered = items.filter((e) => matches(search, e.name, e.event_type, e.city, e.venue));

  return (
    <div>
      <div className="page-header">
        <h1>Events Management</h1>
        <div className="toolbar">
          <input
            className="search-input"
            placeholder="Search events..."
            aria-label="Search events"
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
                  <td>{formatDate(e.event_date)}</td>
                  <td>{[e.venue, e.city].filter(Boolean).join(', ') || '-'}</td>
                  <td>{e.guest_count.toLocaleString('en-IN')}</td>
                  <td>{formatINR(e.budget)}</td>
                  <td>
                    <span className={`badge ${badgeClass(e.status)}`}>{e.status}</span>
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
      <ListFooter shown={items.length} total={data.total} />

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div
            className="modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="event-modal-title"
            onClick={(e) => e.stopPropagation()}
          >
            <h2 id="event-modal-title">{editId ? 'Edit Event' : 'New Event'}</h2>
            <div className="form-group">
              <label htmlFor="event-name">Event Name *</label>
              <input
                id="event-name"
                className={errors.name ? 'invalid' : ''}
                value={form.name}
                onChange={(e) => set('name', e.target.value)}
                placeholder="e.g. Sharma Wedding"
              />
              {errors.name && <div className="form-error">{errors.name}</div>}
            </div>
            <div className="form-row">
              <div className="form-group">
                <label htmlFor="event-type">Event Type</label>
                <select
                  id="event-type"
                  value={form.event_type}
                  onChange={(e) => set('event_type', e.target.value)}
                >
                  {eventTypes.map((t) => (
                    <option key={t}>{t}</option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label htmlFor="event-status">Status</label>
                <select
                  id="event-status"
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
              <label htmlFor="event-date">Date & Time *</label>
              <input
                id="event-date"
                className={errors.event_date ? 'invalid' : ''}
                type="datetime-local"
                value={form.event_date}
                onChange={(e) => set('event_date', e.target.value)}
              />
              {errors.event_date && <div className="form-error">{errors.event_date}</div>}
            </div>
            <div className="form-row">
              <div className="form-group">
                <label htmlFor="event-venue">Venue</label>
                <input
                  id="event-venue"
                  value={form.venue || ''}
                  onChange={(e) => set('venue', e.target.value)}
                  placeholder="Venue name"
                />
              </div>
              <div className="form-group">
                <label htmlFor="event-city">City</label>
                <input
                  id="event-city"
                  value={form.city || ''}
                  onChange={(e) => set('city', e.target.value)}
                  placeholder="City"
                />
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label htmlFor="event-guests">Guest Count</label>
                <input
                  id="event-guests"
                  className={errors.guest_count ? 'invalid' : ''}
                  type="number"
                  min="0"
                  value={form.guest_count}
                  onChange={(e) => set('guest_count', e.target.value)}
                />
                {errors.guest_count && <div className="form-error">{errors.guest_count}</div>}
              </div>
              <div className="form-group">
                <label htmlFor="event-budget">Budget (INR)</label>
                <input
                  id="event-budget"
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
              <label htmlFor="event-description">Description</label>
              <textarea
                id="event-description"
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
