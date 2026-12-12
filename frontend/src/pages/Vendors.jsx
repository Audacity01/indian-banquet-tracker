import { useState, useEffect } from 'react';
import { getVendors, createVendor, updateVendor, deleteVendor } from '../services/api';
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

const empty = {
  name: '',
  category: 'Catering',
  contact_person: '',
  phone: '',
  email: '',
  address: '',
  city: '',
  rating: 0,
};

export default function Vendors() {
  const [items, setItems] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ ...empty });
  const [editId, setEditId] = useState(null);
  const [filterCat, setFilterCat] = useState('');
  const [search, setSearch] = useState('');
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(true);
  const toast = useToast();

  const load = () => {
    setLoading(true);
    const params = filterCat ? { category: filterCat } : {};
    getVendors(params)
      .then((r) => setItems(r.data))
      .catch(() => toast('Failed to load vendors', 'error'))
      .finally(() => setLoading(false));
  };
  useEffect(() => {
    load();
  }, [filterCat]);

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
    if (!form.name.trim()) e.name = 'Vendor name is required';
    if (form.email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email))
      e.email = 'Invalid email format';
    if (form.phone && !/^[\d\s+\-()]{7,20}$/.test(form.phone)) e.phone = 'Invalid phone number';
    setErrors(e);
    return Object.keys(e).length === 0;
  };

  const save = async () => {
    if (!validate()) return;
    try {
      const payload = { ...form, rating: Number(form.rating) };
      if (editId) await updateVendor(editId, payload);
      else await createVendor(payload);
      setShowModal(false);
      toast(editId ? 'Vendor updated successfully' : 'Vendor created successfully');
      load();
    } catch {
      toast('Failed to save vendor', 'error');
    }
  };

  const remove = async (id) => {
    if (!confirm('Delete this vendor? Associated bids and costs will also be removed.')) return;
    try {
      await deleteVendor(id);
      toast('Vendor deleted');
      load();
    } catch {
      toast('Failed to delete vendor', 'error');
    }
  };

  const set = (k, v) => {
    setForm((f) => ({ ...f, [k]: v }));
    setErrors((e) => ({ ...e, [k]: undefined }));
  };

  const renderStars = (rating) => {
    const full = Math.floor(rating);
    const half = rating % 1 >= 0.5 ? 1 : 0;
    return '\u2605'.repeat(full) + (half ? '\u00BD' : '') + '\u2606'.repeat(5 - full - half);
  };

  const filtered = items.filter(
    (v) =>
      v.name.toLowerCase().includes(search.toLowerCase()) ||
      (v.contact_person || '').toLowerCase().includes(search.toLowerCase()) ||
      (v.city || '').toLowerCase().includes(search.toLowerCase()) ||
      (v.email || '').toLowerCase().includes(search.toLowerCase()),
  );

  if (loading) return <div className="spinner" />;

  return (
    <div>
      <div className="page-header">
        <h1>Vendor Management</h1>
        <div style={{ display: 'flex', gap: 12 }}>
          <input
            className="search-input"
            placeholder="Search vendors..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <select
            className="btn btn-secondary"
            value={filterCat}
            onChange={(e) => setFilterCat(e.target.value)}
          >
            <option value="">All Categories</option>
            {CATEGORIES.map((c) => (
              <option key={c}>{c}</option>
            ))}
          </select>
          <button className="btn btn-primary" onClick={openNew}>
            + New Vendor
          </button>
        </div>
      </div>

      <div className="table-container">
        {filtered.length === 0 ? (
          <div className="empty-state">
            <p>
              {items.length === 0
                ? 'No vendors yet. Add your first vendor!'
                : 'No vendors match your search.'}
            </p>
          </div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Name</th>
                <th>Category</th>
                <th>Contact</th>
                <th>Phone</th>
                <th>Email</th>
                <th>City</th>
                <th>Rating</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((v) => (
                <tr key={v.id}>
                  <td>
                    <strong>{v.name}</strong>
                  </td>
                  <td>
                    <span className="badge planning">{v.category}</span>
                  </td>
                  <td>{v.contact_person || '-'}</td>
                  <td>{v.phone || '-'}</td>
                  <td className="desc-cell">{v.email || '-'}</td>
                  <td>{v.city || '-'}</td>
                  <td style={{ color: '#e97d00', whiteSpace: 'nowrap' }}>
                    {renderStars(v.rating)}
                  </td>
                  <td className="actions">
                    <button className="btn btn-sm btn-secondary" onClick={() => openEdit(v)}>
                      Edit
                    </button>
                    <button className="btn btn-sm btn-danger" onClick={() => remove(v.id)}>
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
            <h2>{editId ? 'Edit Vendor' : 'New Vendor'}</h2>
            <div className="form-group">
              <label>Vendor Name *</label>
              <input
                className={errors.name ? 'invalid' : ''}
                value={form.name}
                onChange={(e) => set('name', e.target.value)}
                placeholder="e.g. Royal Caterers"
              />
              {errors.name && <div className="form-error">{errors.name}</div>}
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Category</label>
                <select value={form.category} onChange={(e) => set('category', e.target.value)}>
                  {CATEGORIES.map((c) => (
                    <option key={c}>{c}</option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label>Rating (0-5)</label>
                <input
                  type="number"
                  min="0"
                  max="5"
                  step="0.5"
                  value={form.rating}
                  onChange={(e) => set('rating', e.target.value)}
                />
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Contact Person</label>
                <input
                  value={form.contact_person || ''}
                  onChange={(e) => set('contact_person', e.target.value)}
                />
              </div>
              <div className="form-group">
                <label>Phone</label>
                <input
                  className={errors.phone ? 'invalid' : ''}
                  value={form.phone || ''}
                  onChange={(e) => set('phone', e.target.value)}
                  placeholder="+91 XXXXX XXXXX"
                />
                {errors.phone && <div className="form-error">{errors.phone}</div>}
              </div>
            </div>
            <div className="form-group">
              <label>Email</label>
              <input
                className={errors.email ? 'invalid' : ''}
                type="email"
                value={form.email || ''}
                onChange={(e) => set('email', e.target.value)}
              />
              {errors.email && <div className="form-error">{errors.email}</div>}
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>City</label>
                <input value={form.city || ''} onChange={(e) => set('city', e.target.value)} />
              </div>
              <div className="form-group">
                <label>Address</label>
                <input
                  value={form.address || ''}
                  onChange={(e) => set('address', e.target.value)}
                />
              </div>
            </div>
            <div className="form-actions">
              <button className="btn btn-secondary" onClick={() => setShowModal(false)}>
                Cancel
              </button>
              <button className="btn btn-primary" onClick={save}>
                Save Vendor
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
