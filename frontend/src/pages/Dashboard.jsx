import { useCallback } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import ErrorState from '../components/ErrorState';
import Spinner from '../components/Spinner';
import { CHART_COLORS } from '../constants';
import { useApiData } from '../hooks/useApiData';
import {
  getBudgetOverview,
  getCostBreakdown,
  getDashboard,
  getRecentActivity,
} from '../services/api';
import { badgeClass, formatCompactINR, formatDate, formatINR } from '../utils/format';

export default function Dashboard() {
  const fetchAll = useCallback(
    () =>
      Promise.all([getDashboard(), getBudgetOverview(), getCostBreakdown(), getRecentActivity()]),
    [],
  );
  const { data, error, reload } = useApiData(fetchAll);

  if (error && !data) {
    return <ErrorState message="Could not load the dashboard." onRetry={reload} />;
  }
  if (!data) return <Spinner />;

  const [stats, budgets, costData, activity] = data;
  const remaining = stats.total_budget - stats.total_actual_cost;

  return (
    <div>
      <div className="page-header">
        <h1>Dashboard</h1>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon blue">☆</div>
          <div className="label">Events</div>
          <div className="value blue">{stats.total_events}</div>
        </div>
        <div className="stat-card">
          <div className="stat-icon green">⚙</div>
          <div className="label">Vendors</div>
          <div className="value green">{stats.total_vendors}</div>
        </div>
        <div className="stat-card">
          <div className="stat-icon orange">✉</div>
          <div className="label">Bids (pending / accepted)</div>
          <div className="value orange">
            {stats.total_bids}{' '}
            <span className="muted">
              ({stats.pending_bids} / {stats.accepted_bids})
            </span>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon red">₹</div>
          <div className="label">Budget Used</div>
          <div className="value red">{stats.budget_utilization}%</div>
        </div>
        <div className="stat-card">
          <div className="label">Total Budget</div>
          <div className="value">{formatINR(stats.total_budget)}</div>
        </div>
        <div className="stat-card">
          <div className="label">Estimated Cost</div>
          <div className="value blue">{formatINR(stats.total_estimated_cost)}</div>
        </div>
        <div className="stat-card">
          <div className="label">Actual Cost</div>
          <div className="value">{formatINR(stats.total_actual_cost)}</div>
        </div>
        <div className="stat-card">
          <div className="label">Budget Remaining</div>
          <div className={`value ${remaining >= 0 ? 'green' : 'red'}`}>{formatINR(remaining)}</div>
        </div>
      </div>

      <div className="charts-grid">
        {budgets.length > 0 && (
          <div className="chart-card chart-wide">
            <h3>Budget vs Cost by Event</h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={budgets}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="event_name" fontSize={12} />
                <YAxis fontSize={12} tickFormatter={formatCompactINR} />
                <Tooltip formatter={(v) => formatINR(v)} />
                <Legend />
                <Bar dataKey="budget" fill="#636e72" name="Budget" radius={[4, 4, 0, 0]} />
                <Bar
                  dataKey="estimated_cost"
                  fill="#0f3460"
                  name="Estimated"
                  radius={[4, 4, 0, 0]}
                />
                <Bar dataKey="actual_cost" fill="#e94560" name="Actual" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}

        {costData.length > 0 && (
          <>
            <div className="chart-card">
              <h3>Cost Breakdown by Category</h3>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={costData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="category" fontSize={12} />
                  <YAxis fontSize={12} tickFormatter={formatCompactINR} />
                  <Tooltip formatter={(v) => formatINR(v)} />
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
              <h3>Actual Cost by Category</h3>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={costData}
                    dataKey="total_actual"
                    nameKey="category"
                    cx="50%"
                    cy="50%"
                    outerRadius={100}
                    innerRadius={50}
                    label={({ category, percent }) => `${category} ${(percent * 100).toFixed(0)}%`}
                  >
                    {costData.map((row, i) => (
                      <Cell key={row.category} fill={CHART_COLORS[i % CHART_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(v) => formatINR(v)} />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </>
        )}

        {activity.upcoming_events.length > 0 && (
          <div className="chart-card">
            <h3>Upcoming Events</h3>
            <ul className="activity-list">
              {activity.upcoming_events.map((e) => (
                <li key={e.id}>
                  <div>
                    <div className="activity-label">{e.name}</div>
                    <div className="activity-meta">
                      {e.event_type} · {[e.venue, e.city].filter(Boolean).join(', ')} ·{' '}
                      {e.guest_count} guests
                    </div>
                  </div>
                  <span className="badge planning">{formatDate(e.event_date)}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {activity.recent_bids.length > 0 && (
          <div className="chart-card">
            <h3>Recent Bids</h3>
            <ul className="activity-list">
              {activity.recent_bids.map((b) => (
                <li key={b.id}>
                  <div>
                    <div className="activity-label">
                      {b.vendor_name} → {b.event_name}
                    </div>
                    <div className="activity-meta">
                      {formatINR(b.bid_amount)} · {formatDate(b.submitted_at)}
                    </div>
                  </div>
                  <span className={`badge ${badgeClass(b.status)}`}>{b.status}</span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {stats.total_events === 0 && (
        <div className="empty-state">
          <p>No events yet. Start on the Events page, or load the demo data (see the README).</p>
        </div>
      )}
    </div>
  );
}
