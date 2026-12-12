import { lazy, Suspense } from 'react';
import { BrowserRouter, NavLink, Route, Routes } from 'react-router';
import Spinner from './components/Spinner';
import ToastProvider from './components/ToastProvider';
import MetaProvider from './context/MetaProvider';

// One chunk per page: Recharts only loads with the pages that draw charts.
const Dashboard = lazy(() => import('./pages/Dashboard'));
const Events = lazy(() => import('./pages/Events'));
const Vendors = lazy(() => import('./pages/Vendors'));
const Bids = lazy(() => import('./pages/Bids'));
const Costs = lazy(() => import('./pages/Costs'));
const PriceAnalysis = lazy(() => import('./pages/PriceAnalysis'));

const NAV = [
  { to: '/', label: 'Dashboard', icon: '▣', end: true },
  { to: '/events', label: 'Events', icon: '☆' },
  { to: '/vendors', label: 'Vendors', icon: '⚙' },
  { to: '/bids', label: 'Biddings', icon: '✉' },
  { to: '/costs', label: 'Costs', icon: '₹' },
  { to: '/analysis', label: 'Price Analysis', icon: '☰' },
];

export default function App() {
  return (
    <BrowserRouter>
      <ToastProvider>
        <div className="app-layout">
          <aside className="sidebar">
            <div className="sidebar-header">
              <h2>Banquet Tracker</h2>
              <p>Indian Banquet Bidding System</p>
            </div>
            <nav>
              {NAV.map((item) => (
                <NavLink key={item.to} to={item.to} end={item.end}>
                  <span className="icon" aria-hidden="true">
                    {item.icon}
                  </span>{' '}
                  {item.label}
                </NavLink>
              ))}
            </nav>
          </aside>
          <main className="main-content">
            <MetaProvider>
              <Suspense fallback={<Spinner />}>
                <Routes>
                  <Route path="/" element={<Dashboard />} />
                  <Route path="/events" element={<Events />} />
                  <Route path="/vendors" element={<Vendors />} />
                  <Route path="/bids" element={<Bids />} />
                  <Route path="/costs" element={<Costs />} />
                  <Route path="/analysis" element={<PriceAnalysis />} />
                  <Route path="*" element={<p>Page not found.</p>} />
                </Routes>
              </Suspense>
            </MetaProvider>
          </main>
        </div>
      </ToastProvider>
    </BrowserRouter>
  );
}
