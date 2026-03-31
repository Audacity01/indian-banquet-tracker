import axios from 'axios';

const API = axios.create({ baseURL: '/api' });

// Events
export const getEvents = (params) => API.get('/events/', { params });
export const getEvent = (id) => API.get(`/events/${id}`);
export const createEvent = (data) => API.post('/events/', data);
export const updateEvent = (id, data) => API.put(`/events/${id}`, data);
export const deleteEvent = (id) => API.delete(`/events/${id}`);

// Vendors
export const getVendors = (params) => API.get('/vendors/', { params });
export const getVendor = (id) => API.get(`/vendors/${id}`);
export const createVendor = (data) => API.post('/vendors/', data);
export const updateVendor = (id, data) => API.put(`/vendors/${id}`, data);
export const deleteVendor = (id) => API.delete(`/vendors/${id}`);

// Bids
export const getBids = (params) => API.get('/bids/', { params });
export const getBid = (id) => API.get(`/bids/${id}`);
export const createBid = (data) => API.post('/bids/', data);
export const updateBid = (id, data) => API.put(`/bids/${id}`, data);
export const deleteBid = (id) => API.delete(`/bids/${id}`);

// Costs
export const getCosts = (params) => API.get('/costs/', { params });
export const getCost = (id) => API.get(`/costs/${id}`);
export const createCost = (data) => API.post('/costs/', data);
export const updateCost = (id, data) => API.put(`/costs/${id}`, data);
export const deleteCost = (id) => API.delete(`/costs/${id}`);

// Analytics
export const getDashboard = () => API.get('/analytics/dashboard');
export const getPriceAnalysis = () => API.get('/analytics/price-analysis');
export const getVendorComparison = (params) => API.get('/analytics/vendor-comparison', { params });
export const getCostBreakdown = (params) => API.get('/analytics/cost-breakdown', { params });
export const getRecentActivity = () => API.get('/analytics/recent-activity');
