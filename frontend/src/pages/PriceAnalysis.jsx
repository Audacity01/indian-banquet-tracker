import { useCallback, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import ErrorState from '../components/ErrorState';
import Spinner from '../components/Spinner';
import { useMeta } from '../context/meta';
import { useApiData } from '../hooks/useApiData';
import { getPriceAnalysis, getVendorComparison } from '../services/api';
import { formatCompactINR, formatINR } from '../utils/format';

const rateColor = (rate) => (rate > 50 ? '#0a8754' : rate > 25 ? '#e97d00' : '#c62828');

export default function PriceAnalysis() {
  const { categories } = useMeta();
  const [filterCat, setFilterCat] = useState('');
  const prices = useApiData(getPriceAnalysis);
  const fetchVendors = useCallback(
    () => getVendorComparison(filterCat ? { category: filterCat } : {}),
    [filterCat],
  );
  const vendors = useApiData(fetchVendors);

  const error = prices.error || vendors.error;
  if (error && (!prices.data || !vendors.data)) {
    const retry = () => {
      prices.reload();
      vendors.reload();
    };
    return <ErrorState message="Could not load the price analysis." onRetry={retry} />;
  }
  if (!prices.data || !vendors.data) return <Spinner />;

  const priceData = prices.data;
  const vendorData = vendors.data;
  const totalBids = priceData.reduce((sum, p) => sum + p.total_bids, 0);
  const overallAvg = totalBids
    ? priceData.reduce((sum, p) => sum + p.avg_bid_amount * p.total_bids, 0) / totalBids
    : 0;

  if (priceData.length === 0) {
    return (
      <div>
        <div className="page-header">
          <h1>Price Analysis</h1>
        </div>
        <div className="empty-state">
          <p>No bidding data available for analysis. Add some bids first!</p>
        </div>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <h1>Price Analysis</h1>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="label">Overall Avg Bid</div>
          <div className="value blue">{formatINR(overallAvg)}</div>
        </div>
        {priceData.map((p) => (
          <div className="stat-card" key={p.category}>
            <div className="label">{p.category}</div>
            <div className="value blue">{formatINR(p.avg_bid_amount)}</div>
            <div className="stat-note">
              {formatINR(p.min_bid_amount)} – {formatINR(p.max_bid_amount)} · {p.total_bids} bid
              {p.total_bids !== 1 ? 's' : ''}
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
              <YAxis fontSize={12} tickFormatter={formatCompactINR} />
              <Tooltip formatter={(v) => formatINR(v)} />
              <Legend />
              <Bar dataKey="min_bid_amount" fill="#0a8754" name="Min" radius={[4, 4, 0, 0]} />
              <Bar dataKey="avg_bid_amount" fill="#0f3460" name="Avg" radius={[4, 4, 0, 0]} />
              <Bar dataKey="max_bid_amount" fill="#e94560" name="Max" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <div className="chart-card">
          <h3>Average Bid by Category</h3>
          <ResponsiveContainer width="100%" height={350}>
            <RadarChart data={priceData}>
              <PolarGrid />
              <PolarAngleAxis dataKey="category" fontSize={11} />
              <PolarRadiusAxis fontSize={10} tickFormatter={formatCompactINR} />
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

      <div className="section">
        <div className="section-header">
          <h2>Vendor Price Comparison</h2>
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
        </div>
        <div className="table-container">
          {vendorData.length === 0 ? (
            <div className="empty-state">
              <p>No bids in this category yet.</p>
            </div>
          ) : (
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
                    <td>{formatINR(v.avg_bid)}</td>
                    <td>{v.total_bids}</td>
                    <td>
                      <div className="rate">
                        <div className="rate-track">
                          <div
                            className="rate-bar"
                            style={{
                              width: `${Math.min(v.acceptance_rate, 100)}%`,
                              background: rateColor(v.acceptance_rate),
                            }}
                          />
                        </div>
                        <span className="rate-value">{v.acceptance_rate}%</span>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  );
}
