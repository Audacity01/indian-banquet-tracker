import { useCallback, useState } from 'react';
import ErrorState from '../components/ErrorState';
import ListFooter from '../components/ListFooter';
import Spinner from '../components/Spinner';
import { useMeta } from '../context/meta';
import { useToast } from '../context/toast';
import { useApiData } from '../hooks/useApiData';
import {
  createVendor,
  deleteVendor,
  errorMessage,
  getVendors,
  updateVendor,
} from '../services/api';
import { matches } from '../utils/format';
import { validateVendor } from '../utils/validation';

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

const stars = (rating) => {
  const full = Math.floor(rating);
  const half = rating % 1 >= 0.5 ? 1 : 0;
  return '★'.repeat(full) + (half ? '½' : '') + '☆'.repeat(5 - full - half);
};

export default function Vendors() {
  const { categories } = useMeta();
  const toast = useToast();
  const [filterCat, setFilterCat] = useState('');
  const fetchVendors = useCallback(
    () => getVendors(filterCat ? { category: filterCat } : {}),
    [filterCat],
  );
  const { data, error, reload } = useApiData(fetchVendors);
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
    setForm({ ...item });
    setEditId(item.id);
    setErrors({});
    setShowModal(true);
  };

  const save = async () => {
    const found = validateVendor(form);
    setErrors(found);
    if (Object.keys(found).length) return;
    const payload = {
      name: form.name,
      category: form.category,
      contact_person: form.contact_person,
      phone: form.phone,
      email: form.email,
      address: form.address,
      city: form.city,
      rating: Number(form.rating),
    };
    try {
      if (editId) await updateVendor(editId, payload);
      else await createVendor(payload);
      setShowModal(false);
      toast(editId ? 'Vendor updated' : 'Vendor created');
      reload();
    } catch (err) {
      toast(errorMessage(err, 'Failed to save vendor'), 'error');
    }
  };

  const remove = async (id) => {
    if (!confirm('Delete this vendor? Their bids and unpaid costs will also be removed.')) return;
    try {
      await deleteVendor(id);
      toast('Vendor deleted');
      reload();
    } catch (err) {
      toast(errorMessage(err, 'Failed to delete vendor'), 'error');
    }
  };

  const set = (key, value) => {
    setForm((f) => ({ ...f, [key]: value }));
    setErrors((e) => ({ ...e, [key]: undefined }));
  };

  if (error && !data) return <ErrorState message="Could not load vendors." onRetry={reload} />;
  if (!data) return <Spinner />;

  const items = data.items;
  const filtered = items.filter((v) => matches(search, v.name, v.contact_person, v.city, v.email));

  return (
    <div>
      <div className="page-header">
        <h1>Vendor Management</h1>
        <div className="toolbar">
          <input
            className="search-input"
            placeholder="Search vendors..."
            aria-label="Search vendors"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <select
            className="btn btn-secondary"
            aria-label="Filter by category"
            value={filterCat}
            onChange={(e) => setFilterCat(e.target.value)}
          >
            <option value="">All Categories</option>
            {categories.map((c) => (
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
                  <td className="rating" title={`${v.rating} of 5`}>
                    {stars(v.rating)}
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
      <ListFooter shown={items.length} total={data.total} />

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div
            className="modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="vendor-modal-title"
            onClick={(e) => e.stopPropagation()}
          >
            <h2 id="vendor-modal-title">{editId ? 'Edit Vendor' : 'New Vendor'}</h2>
            <div className="form-group">
              <label htmlFor="vendor-name">Vendor Name *</label>
              <input
                id="vendor-name"
                className={errors.name ? 'invalid' : ''}
                value={form.name}
                onChange={(e) => set('name', e.target.value)}
                placeholder="e.g. Royal Caterers"
              />
              {errors.name && <div className="form-error">{errors.name}</div>}
            </div>
            <div className="form-row">
              <div className="form-group">
                <label htmlFor="vendor-category">Category</label>
                <select
                  id="vendor-category"
                  value={form.category}
                  onChange={(e) => set('category', e.target.value)}
                >
                  {categories.map((c) => (
                    <option key={c}>{c}</option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label htmlFor="vendor-rating">Rating (0-5)</label>
                <input
                  id="vendor-rating"
                  className={errors.rating ? 'invalid' : ''}
                  type="number"
                  min="0"
                  max="5"
                  step="0.5"
                  value={form.rating}
                  onChange={(e) => set('rating', e.target.value)}
                />
                {errors.rating && <div className="form-error">{errors.rating}</div>}
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label htmlFor="vendor-contact">Contact Person</label>
                <input
                  id="vendor-contact"
                  value={form.contact_person || ''}
                  onChange={(e) => set('contact_person', e.target.value)}
                />
              </div>
              <div className="form-group">
                <label htmlFor="vendor-phone">Phone</label>
                <input
                  id="vendor-phone"
                  className={errors.phone ? 'invalid' : ''}
                  value={form.phone || ''}
                  onChange={(e) => set('phone', e.target.value)}
                  placeholder="+91 XXXXX XXXXX"
                />
                {errors.phone && <div className="form-error">{errors.phone}</div>}
              </div>
            </div>
            <div className="form-group">
              <label htmlFor="vendor-email">Email</label>
              <input
                id="vendor-email"
                className={errors.email ? 'invalid' : ''}
                type="email"
                value={form.email || ''}
                onChange={(e) => set('email', e.target.value)}
              />
              {errors.email && <div className="form-error">{errors.email}</div>}
            </div>
            <div className="form-row">
              <div className="form-group">
                <label htmlFor="vendor-city">City</label>
                <input
                  id="vendor-city"
                  value={form.city || ''}
                  onChange={(e) => set('city', e.target.value)}
                />
              </div>
              <div className="form-group">
                <label htmlFor="vendor-address">Address</label>
                <input
                  id="vendor-address"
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
