import { useState, useEffect } from 'react';
import { getPriceAnalysis, getVendorComparison } from '../services/api';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  RadarChart,
  Radar,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
} from 'recharts';

const fmt = (n) =>
  new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0,
  }).format(n);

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

export default function PriceAnalysis() {
  const [priceData, setPriceData] = useState([]);
  const [vendorData, setVendorData] = useState([]);
  const [filterCat, setFilterCat] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      getPriceAnalysis().then((r) => setPriceData(r.data)),
      getVendorComparison().then((r) => setVendorData(r.data)),
    ])
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const loadVendors = (cat) => {
    setFilterCat(cat);
    const params = cat ? { category: cat } : {};
    getVendorComparison(params)
      .then((r) => setVendorData(r.data))
      .catch(() => {});
  };

  if (loading) return <div className="spinner" />;

  const overallAvg =
    priceData.length > 0
      ? priceData.reduce((s, p) => s + p.avg_bid_amount * p.total_bids, 0) /
        priceData.reduce((s, p) => s + p.total_bids, 0)
      : 0;

  return (
    <div>
      <div className="page-header">
        <h1>Price Analysis</h1>
      </div>

      {priceData.length === 0 && vendorData.length === 0 ? (
        <div className="empty-state">
          <p>No bidding data available for analysis. Add some bids first!</p>
        </div>
      ) : (
        <>
          {priceData.length > 0 && (
            <>
              <div className="stats-grid">
                <div className="stat-card">
                  <div className="label">Overall Avg Bid</div>
                  <div className="value blue">{fmt(overallAvg)}</div>
                </div>
                {priceData.map((p) => (
                  <div className="stat-card" key={p.category}>
                    <div className="label">{p.category}</div>
                    <div className="value blue">{fmt(p.avg_bid_amount)}</div>
                    <div style={{ fontSize: 12, color: '#888', marginTop: 4 }}>
                      {fmt(p.min_bid_amount)} &ndash; {fmt(p.max_bid_amount)} &middot;{' '}
                      {p.total_bids} bid{p.total_bids !== 1 ? 's' : ''}
                    </div>
                  </div>
                ))}
              </div>

              <div className="charts-grid">
                <div className="chart-card">
                  <h3>Bid Range by Category</h3>
                  <ResponsiveContainer width="100%" height={350}>
                    <BarChart data={priceData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="category" fontSize={12} />
                      <YAxis fontSize={12} tickFormatter={(v) => `${(v / 1000).toFixed(0)}K`} />
                      <Tooltip formatter={(v) => fmt(v)} />
                      <Legend />
                      <Bar
                        dataKey="min_bid_amount"
                        fill="#0a8754"
                        name="Min"
                        radius={[4, 4, 0, 0]}
                      />
                      <Bar
                        dataKey="avg_bid_amount"
                        fill="#0f3460"
                        name="Avg"
                        radius={[4, 4, 0, 0]}
                      />
                      <Bar
                        dataKey="max_bid_amount"
                        fill="#e94560"
                        name="Max"
                        radius={[4, 4, 0, 0]}
                      />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
                <div className="chart-card">
                  <h3>Category Bid Distribution</h3>
                  <ResponsiveContainer width="100%" height={350}>
                    <RadarChart data={priceData}>
                      <PolarGrid />
                      <PolarAngleAxis dataKey="category" fontSize={11} />
                      <PolarRadiusAxis fontSize={10} />
                      <Radar
                        name="Avg Bid"
                        dataKey="avg_bid_amount"
                        stroke="#e94560"
                        fill="#e94560"
                        fillOpacity={0.3}
                      />
                    </RadarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </>
          )}

          {vendorData.length > 0 && (
            <div style={{ marginTop: 32 }}>
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  marginBottom: 16,
                }}
              >
                <h2 style={{ fontSize: 20 }}>Vendor Price Comparison</h2>
                <select
                  className="btn btn-secondary"
                  value={filterCat}
                  onChange={(e) => loadVendors(e.target.value)}
                >
                  <option value="">All Categories</option>
                  {CATEGORIES.map((c) => (
                    <option key={c}>{c}</option>
                  ))}
                </select>
              </div>
              <div className="table-container">
                <table>
                  <thead>
                    <tr>
                      <th>Vendor</th>
                      <th>Category</th>
                      <th>Avg Bid</th>
                      <th>Total Bids</th>
                      <th>Acceptance Rate</th>
                    </tr>
                  </thead>
                  <tbody>
                    {vendorData.map((v) => (
                      <tr key={v.vendor_id}>
                        <td>
                          <strong>{v.vendor_name}</strong>
                        </td>
                        <td>
                          <span className="badge planning">{v.category}</span>
                        </td>
                        <td>{fmt(v.avg_bid)}</td>
                        <td>{v.total_bids}</td>
                        <td>
                          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                            <div
                              style={{
                                flex: 1,
                                height: 8,
                                background: '#eee',
                                borderRadius: 4,
                                minWidth: 60,
                              }}
                            >
                              <div
                                style={{
                                  width: `${Math.min(v.acceptance_rate, 100)}%`,
                                  height: '100%',
                                  background:
                                    v.acceptance_rate > 50
                                      ? '#0a8754'
                                      : v.acceptance_rate > 25
                                        ? '#e97d00'
                                        : '#c62828',
                                  borderRadius: 4,
                                  transition: 'width 0.3s',
                                }}
                              />
                            </div>
                            <span style={{ fontSize: 13, fontWeight: 600, minWidth: 40 }}>
                              {v.acceptance_rate}%
                            </span>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}
