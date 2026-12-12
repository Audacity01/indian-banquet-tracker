import { useState, useEffect } from 'react';
import { getDashboard, getCostBreakdown, getRecentActivity } from '../services/api';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from 'recharts';

const COLORS = [
  '#e94560',
  '#0f3460',
  '#0a8754',
  '#e97d00',
  '#6c5ce7',
  '#00b894',
  '#fd79a8',
  '#636e72',
];

const fmt = (n) =>
  new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0,
  }).format(n);

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [costData, setCostData] = useState([]);
  const [activity, setActivity] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      getDashboard().then((r) => setStats(r.data)),
      getCostBreakdown().then((r) => setCostData(r.data)),
      getRecentActivity().then((r) => setActivity(r.data)),
    ])
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="spinner" />;

  const savings = stats ? stats.total_estimated_cost - stats.total_actual_cost : 0;

  return (
    <div>
      <div className="page-header">
        <h1>Dashboard</h1>
      </div>

      {stats && (
        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-icon blue">&#9734;</div>
            <div className="label">Total Events</div>
            <div className="value blue">{stats.total_events}</div>
          </div>
          <div className="stat-card">
            <div className="stat-icon green">&#9881;</div>
            <div className="label">Total Vendors</div>
            <div className="value green">{stats.total_vendors}</div>
          </div>
          <div className="stat-card">
            <div className="stat-icon orange">&#9993;</div>
            <div className="label">Total Bids</div>
            <div className="value orange">{stats.total_bids}</div>
          </div>
          <div className="stat-card">
            <div className="stat-icon red">&#8377;</div>
            <div className="label">Budget Utilization</div>
            <div className="value red">{stats.budget_utilization}%</div>
          </div>
          <div className="stat-card">
            <div className="label">Estimated Cost</div>
            <div className="value blue">{fmt(stats.total_estimated_cost)}</div>
          </div>
          <div className="stat-card">
            <div className="label">Actual Cost</div>
            <div className="value">{fmt(stats.total_actual_cost)}</div>
          </div>
          <div className="stat-card">
            <div className="label">Savings</div>
            <div className={`value ${savings >= 0 ? 'green' : 'red'}`}>{fmt(savings)}</div>
          </div>
          <div className="stat-card">
            <div className="label">Pending / Accepted</div>
            <div className="value orange">
              {stats.pending_bids} <span style={{ fontSize: 16, color: '#999' }}>/</span>{' '}
              <span className="green">{stats.accepted_bids}</span>
            </div>
          </div>
        </div>
      )}

      <div className="charts-grid">
        {costData.length > 0 && (
          <>
            <div className="chart-card">
              <h3>Cost Breakdown by Category</h3>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={costData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="category" fontSize={12} />
                  <YAxis fontSize={12} tickFormatter={(v) => `${(v / 1000).toFixed(0)}K`} />
                  <Tooltip formatter={(v) => fmt(v)} />
                  <Legend />
                  <Bar
                    dataKey="total_estimated"
                    fill="#0f3460"
                    name="Estimated"
                    radius={[4, 4, 0, 0]}
                  />
                  <Bar dataKey="total_actual" fill="#e94560" name="Actual" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <div className="chart-card">
              <h3>Category Distribution</h3>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={costData}
                    dataKey="total_estimated"
                    nameKey="category"
                    cx="50%"
                    cy="50%"
                    outerRadius={100}
                    innerRadius={50}
                    label={({ category, percent }) => `${category} ${(percent * 100).toFixed(0)}%`}
                  >
                    {costData.map((_, i) => (
                      <Cell key={i} fill={COLORS[i % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(v) => fmt(v)} />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </>
        )}

        {activity?.upcoming_events?.length > 0 && (
          <div className="chart-card">
            <h3>Upcoming Events</h3>
            <ul className="activity-list">
              {activity.upcoming_events.map((e) => (
                <li key={e.id}>
                  <div>
                    <div className="activity-label">{e.name}</div>
                    <div className="activity-meta">
                      {e.event_type} &middot; {e.venue}
                      {e.city ? `, ${e.city}` : ''} &middot; {e.guest_count} guests
                    </div>
                  </div>
                  <span className="badge planning">
                    {new Date(e.event_date).toLocaleDateString('en-IN', {
                      day: 'numeric',
                      month: 'short',
                      year: 'numeric',
                    })}
                  </span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {activity?.recent_bids?.length > 0 && (
          <div className="chart-card">
            <h3>Recent Bids</h3>
            <ul className="activity-list">
              {activity.recent_bids.map((b) => (
                <li key={b.id}>
                  <div>
                    <div className="activity-label">
                      {b.vendor_name} &rarr; {b.event_name}
                    </div>
                    <div className="activity-meta">
                      {fmt(b.bid_amount)} &middot;{' '}
                      {b.submitted_at ? new Date(b.submitted_at).toLocaleDateString('en-IN') : ''}
                    </div>
                  </div>
                  <span className={`badge ${b.status.toLowerCase()}`}>{b.status}</span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}
