import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom';
import { ToastProvider } from './components/Toast';
import Dashboard from './pages/Dashboard';
import Events from './pages/Events';
import Vendors from './pages/Vendors';
import Bids from './pages/Bids';
import Costs from './pages/Costs';
import PriceAnalysis from './pages/PriceAnalysis';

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
              <NavLink to="/" end>
                <span className="icon">&#9635;</span> Dashboard
              </NavLink>
              <NavLink to="/events">
                <span className="icon">&#9734;</span> Events
              </NavLink>
              <NavLink to="/vendors">
                <span className="icon">&#9881;</span> Vendors
              </NavLink>
              <NavLink to="/bids">
                <span className="icon">&#9993;</span> Biddings
              </NavLink>
              <NavLink to="/costs">
                <span className="icon">&#8377;</span> Costs
              </NavLink>
              <NavLink to="/analysis">
                <span className="icon">&#9776;</span> Price Analysis
              </NavLink>
            </nav>
          </aside>
          <main className="main-content">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/events" element={<Events />} />
              <Route path="/vendors" element={<Vendors />} />
              <Route path="/bids" element={<Bids />} />
              <Route path="/costs" element={<Costs />} />
              <Route path="/analysis" element={<PriceAnalysis />} />
            </Routes>
          </main>
        </div>
      </ToastProvider>
    </BrowserRouter>
  );
}
