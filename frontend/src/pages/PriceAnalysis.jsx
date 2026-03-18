import { useState, useEffect } from 'react';
import { getPriceAnalysis, getVendorComparison } from '../services/api';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis } from 'recharts';

const fmt = (n) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(n);

export default function PriceAnalysis() {
  const [priceData, setPriceData] = useState([]);
  const [vendorData, setVendorData] = useState([]);

  useEffect(() => {
    getPriceAnalysis().then(r => setPriceData(r.data)).catch(() => {});
    getVendorComparison().then(r => setVendorData(r.data)).catch(() => {});
  }, []);

  return (
    <div>
      <div className="page-header">
        <h1>Price Analysis</h1>
      </div>

      {priceData.length === 0 && vendorData.length === 0 ? (
        <div className="empty-state"><p>No bidding data available for analysis. Add some bids first!</p></div>
      ) : (
        <>
          {priceData.length > 0 && (
            <>
              <div className="stats-grid">
                {priceData.map(p => (
                  <div className="stat-card" key={p.category}>
                    <div className="label">{p.category}</div>
                    <div className="value blue">{fmt(p.avg_bid_amount)}</div>
                    <div style={{ fontSize: 12, color: '#888', marginTop: 4 }}>
                      Range: {fmt(p.min_bid_amount)} - {fmt(p.max_bid_amount)} | {p.total_bids} bids
                    </div>
                  </div>
                ))}
              </div>

              <div className="charts-grid">
                <div className="chart-card">
                  <h3>Average Bid by Category</h3>
                  <ResponsiveContainer width="100%" height={350}>
                    <BarChart data={priceData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="category" fontSize={12} />
                      <YAxis fontSize={12} />
                      <Tooltip formatter={(v) => fmt(v)} />
                      <Bar dataKey="min_bid_amount" fill="#0a8754" name="Min Bid" />
                      <Bar dataKey="avg_bid_amount" fill="#0f3460" name="Avg Bid" />
                      <Bar dataKey="max_bid_amount" fill="#e94560" name="Max Bid" />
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
                      <Radar name="Avg Bid" dataKey="avg_bid_amount" stroke="#e94560" fill="#e94560" fillOpacity={0.3} />
                    </RadarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </>
          )}

          {vendorData.length > 0 && (
            <div style={{ marginTop: 32 }}>
              <h2 style={{ fontSize: 20, marginBottom: 16 }}>Vendor Price Comparison</h2>
              <div className="table-container">
                <table>
                  <thead>
                    <tr>
                      <th>Vendor</th><th>Category</th><th>Avg Bid</th><th>Total Bids</th><th>Acceptance Rate</th>
                    </tr>
                  </thead>
                  <tbody>
                    {vendorData.map(v => (
                      <tr key={v.vendor_id}>
                        <td><strong>{v.vendor_name}</strong></td>
                        <td><span className="badge planning">{v.category}</span></td>
                        <td>{fmt(v.avg_bid)}</td>
                        <td>{v.total_bids}</td>
                        <td>
                          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                            <div style={{ flex: 1, height: 8, background: '#eee', borderRadius: 4 }}>
                              <div style={{ width: `${v.acceptance_rate}%`, height: '100%', background: v.acceptance_rate > 50 ? '#0a8754' : '#e97d00', borderRadius: 4 }} />
                            </div>
                            <span style={{ fontSize: 13 }}>{v.acceptance_rate}%</span>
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
