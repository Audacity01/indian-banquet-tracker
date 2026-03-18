import { useState, useEffect } from 'react';
import { getVendors, createVendor, updateVendor, deleteVendor } from '../services/api';

const CATEGORIES = ['Catering', 'Decoration', 'Venue', 'Entertainment', 'Photography', 'Transportation', 'Florist', 'Lighting', 'Other'];

const empty = { name: '', category: 'Catering', contact_person: '', phone: '', email: '', address: '', city: '', rating: 0 };

export default function Vendors() {
  const [items, setItems] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ ...empty });
  const [editId, setEditId] = useState(null);
  const [filterCat, setFilterCat] = useState('');

  const load = () => {
    const params = filterCat ? { category: filterCat } : {};
    getVendors(params).then(r => setItems(r.data)).catch(() => {});
  };
  useEffect(() => { load(); }, [filterCat]);

  const openNew = () => { setForm({ ...empty }); setEditId(null); setShowModal(true); };
  const openEdit = (item) => { setForm({ ...item }); setEditId(item.id); setShowModal(true); };

  const save = async () => {
    const payload = { ...form, rating: Number(form.rating) };
    if (editId) await updateVendor(editId, payload);
    else await createVendor(payload);
    setShowModal(false);
    load();
  };

  const remove = async (id) => {
    if (!confirm('Delete this vendor?')) return;
    await deleteVendor(id);
    load();
  };

  const set = (k, v) => setForm(f => ({ ...f, [k]: v }));

  const renderStars = (rating) => {
    const stars = Math.round(rating);
    return '★'.repeat(stars) + '☆'.repeat(5 - stars);
  };

  return (
    <div>
      <div className="page-header">
        <h1>Vendor Management</h1>
        <div style={{ display: 'flex', gap: 12 }}>
          <select className="btn btn-secondary" value={filterCat} onChange={e => setFilterCat(e.target.value)}>
            <option value="">All Categories</option>
            {CATEGORIES.map(c => <option key={c}>{c}</option>)}
          </select>
          <button className="btn btn-primary" onClick={openNew}>+ New Vendor</button>
        </div>
      </div>

      <div className="table-container">
        {items.length === 0 ? (
          <div className="empty-state"><p>No vendors yet. Add your first vendor!</p></div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Name</th><th>Category</th><th>Contact</th><th>Phone</th><th>City</th><th>Rating</th><th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {items.map(v => (
                <tr key={v.id}>
                  <td><strong>{v.name}</strong></td>
                  <td><span className="badge planning">{v.category}</span></td>
                  <td>{v.contact_person}</td>
                  <td>{v.phone}</td>
                  <td>{v.city}</td>
                  <td style={{ color: '#e97d00' }}>{renderStars(v.rating)}</td>
                  <td className="actions">
                    <button className="btn btn-sm btn-secondary" onClick={() => openEdit(v)}>Edit</button>
                    <button className="btn btn-sm btn-danger" onClick={() => remove(v.id)}>Delete</button>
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
            <h2>{editId ? 'Edit Vendor' : 'New Vendor'}</h2>
            <div className="form-group">
              <label>Vendor Name</label>
              <input value={form.name} onChange={e => set('name', e.target.value)} placeholder="e.g. Royal Caterers" />
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Category</label>
                <select value={form.category} onChange={e => set('category', e.target.value)}>
                  {CATEGORIES.map(c => <option key={c}>{c}</option>)}
                </select>
              </div>
              <div className="form-group">
                <label>Rating (0-5)</label>
                <input type="number" min="0" max="5" step="0.5" value={form.rating} onChange={e => set('rating', e.target.value)} />
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Contact Person</label>
                <input value={form.contact_person || ''} onChange={e => set('contact_person', e.target.value)} />
              </div>
              <div className="form-group">
                <label>Phone</label>
                <input value={form.phone || ''} onChange={e => set('phone', e.target.value)} />
              </div>
            </div>
            <div className="form-group">
              <label>Email</label>
              <input type="email" value={form.email || ''} onChange={e => set('email', e.target.value)} />
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>City</label>
                <input value={form.city || ''} onChange={e => set('city', e.target.value)} />
              </div>
              <div className="form-group">
                <label>Address</label>
                <input value={form.address || ''} onChange={e => set('address', e.target.value)} />
              </div>
            </div>
            <div className="form-actions">
              <button className="btn btn-secondary" onClick={() => setShowModal(false)}>Cancel</button>
              <button className="btn btn-primary" onClick={save}>Save Vendor</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
