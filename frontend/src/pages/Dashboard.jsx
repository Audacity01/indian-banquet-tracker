import { useState, useEffect } from 'react';
import { getDashboard, getCostBreakdown } from '../services/api';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

const COLORS = ['#e94560', '#0f3460', '#0a8754', '#e97d00', '#6c5ce7', '#00b894', '#fd79a8', '#636e72'];

const fmt = (n) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(n);

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [costData, setCostData] = useState([]);

  useEffect(() => {
    getDashboard().then(r => setStats(r.data)).catch(() => {});
    getCostBreakdown().then(r => setCostData(r.data)).catch(() => {});
  }, []);

  if (!stats) return <div className="empty-state"><p>Loading dashboard...</p></div>;

  return (
    <div>
      <div className="page-header"><h1>Dashboard</h1></div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="label">Total Events</div>
          <div className="value blue">{stats.total_events}</div>
        </div>
        <div className="stat-card">
          <div className="label">Total Vendors</div>
          <div className="value green">{stats.total_vendors}</div>
        </div>
        <div className="stat-card">
          <div className="label">Total Bids</div>
          <div className="value orange">{stats.total_bids}</div>
        </div>
        <div className="stat-card">
          <div className="label">Budget Utilization</div>
          <div className="value red">{stats.budget_utilization}%</div>
        </div>
        <div className="stat-card">
          <div className="label">Estimated Cost</div>
          <div className="value">{fmt(stats.total_estimated_cost)}</div>
        </div>
        <div className="stat-card">
          <div className="label">Actual Cost</div>
          <div className="value">{fmt(stats.total_actual_cost)}</div>
        </div>
        <div className="stat-card">
          <div className="label">Pending Bids</div>
          <div className="value orange">{stats.pending_bids}</div>
        </div>
        <div className="stat-card">
          <div className="label">Accepted Bids</div>
          <div className="value green">{stats.accepted_bids}</div>
        </div>
      </div>

      {costData.length > 0 && (
        <div className="charts-grid">
          <div className="chart-card">
            <h3>Cost Breakdown by Category</h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={costData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="category" fontSize={12} />
                <YAxis fontSize={12} />
                <Tooltip formatter={(v) => fmt(v)} />
                <Bar dataKey="total_estimated" fill="#0f3460" name="Estimated" />
                <Bar dataKey="total_actual" fill="#e94560" name="Actual" />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="chart-card">
            <h3>Category Distribution</h3>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie data={costData} dataKey="total_actual" nameKey="category" cx="50%" cy="50%" outerRadius={100} label={({ category }) => category}>
                  {costData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                </Pie>
                <Tooltip formatter={(v) => fmt(v)} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  );
}
