import axios from 'axios';

// VITE_API_URL is read at build time. The default, /api, works with the Vite dev proxy and with
// the nginx proxy in the Docker image.
const API = axios.create({ baseURL: import.meta.env.VITE_API_URL || '/api' });

// Lists return a JSON array; the total row count comes in the X-Total-Count header.
const toList = (response) => ({
  items: response.data,
  total: Number(response.headers['x-total-count'] ?? response.data.length),
});
const toData = (response) => response.data;

// Dropdowns need every event and vendor, not just the first page.
const ALL = { limit: 500 };

// Metadata: categories, event types and statuses, from the backend enums
export const getMeta = () => API.get('/meta').then(toData);

// Events
export const getEvents = (params) => API.get('/events/', { params }).then(toList);
export const getAllEvents = () => API.get('/events/', { params: ALL }).then(toData);
export const createEvent = (data) => API.post('/events/', data).then(toData);
export const updateEvent = (id, data) => API.put(`/events/${id}`, data).then(toData);
export const deleteEvent = (id) => API.delete(`/events/${id}`);

// Vendors
export const getVendors = (params) => API.get('/vendors/', { params }).then(toList);
export const getAllVendors = () => API.get('/vendors/', { params: ALL }).then(toData);
export const createVendor = (data) => API.post('/vendors/', data).then(toData);
export const updateVendor = (id, data) => API.put(`/vendors/${id}`, data).then(toData);
export const deleteVendor = (id) => API.delete(`/vendors/${id}`);

// Bids
export const getBids = (params) => API.get('/bids/', { params }).then(toList);
export const createBid = (data) => API.post('/bids/', data).then(toData);
export const updateBid = (id, data) => API.put(`/bids/${id}`, data).then(toData);
export const deleteBid = (id) => API.delete(`/bids/${id}`);

// Costs
export const getCosts = (params) => API.get('/costs/', { params }).then(toList);
export const createCost = (data) => API.post('/costs/', data).then(toData);
export const updateCost = (id, data) => API.put(`/costs/${id}`, data).then(toData);
export const deleteCost = (id) => API.delete(`/costs/${id}`);

// Analytics
export const getDashboard = () => API.get('/analytics/dashboard').then(toData);
export const getBudgetOverview = () => API.get('/analytics/budget').then(toData);
export const getPriceAnalysis = () => API.get('/analytics/price-analysis').then(toData);
export const getVendorComparison = (params) =>
  API.get('/analytics/vendor-comparison', { params }).then(toData);
export const getCostBreakdown = (params) =>
  API.get('/analytics/cost-breakdown', { params }).then(toData);
export const getRecentActivity = () => API.get('/analytics/recent-activity').then(toData);

/** The API's own message ("detail") when there is one, otherwise the fallback. */
export function errorMessage(error, fallback) {
  const detail = error?.response?.data?.detail;
  if (typeof detail === 'string') return detail;
  if (Array.isArray(detail) && detail[0]?.msg) return detail[0].msg.replace(/^Value error, /, '');
  return fallback;
}
