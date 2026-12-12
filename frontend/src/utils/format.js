const inr = new Intl.NumberFormat('en-IN', {
  style: 'currency',
  currency: 'INR',
  maximumFractionDigits: 0,
});

/** 2800000 -> "₹28,00,000" (Indian digit grouping). */
export const formatINR = (amount) => inr.format(Number(amount) || 0);

/** Chart axis ticks in the units Indian budgets are discussed in: 28L, 1.2Cr, 45K. */
export function formatCompactINR(amount) {
  const value = Number(amount) || 0;
  const abs = Math.abs(value);
  const trim = (n) => Number(n.toFixed(1)).toString();
  if (abs >= 1e7) return `${trim(value / 1e7)}Cr`;
  if (abs >= 1e5) return `${trim(value / 1e5)}L`;
  if (abs >= 1e3) return `${trim(value / 1e3)}K`;
  return String(value);
}

/** "2027-02-14T19:00:00" -> "14 Feb 2027". */
export const formatDate = (iso) =>
  iso
    ? new Date(iso).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
    : '-';

/** ISO date-time -> the value a <input type="datetime-local"> expects. */
export const toDateTimeInput = (iso) => (iso ? iso.slice(0, 16) : '');

/** CSS class for a status badge: "In Progress" -> "in-progress". */
export const badgeClass = (status) => status.toLowerCase().replace(/\s+/g, '-');

/** Matches when any of the given fields contains the search text (case-insensitive). */
export const matches = (search, ...fields) => {
  const needle = search.trim().toLowerCase();
  return !needle || fields.some((field) => (field || '').toLowerCase().includes(needle));
};
