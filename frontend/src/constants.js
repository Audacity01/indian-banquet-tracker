// UI-only constants. Categories, event types and statuses are NOT here: they come from the
// backend's enums through GET /api/meta (see context/MetaProvider.jsx), so the two cannot drift.

/** The happy path a bid moves along; Rejected is shown on its own. */
export const BID_FLOW = ['Pending', 'Negotiating', 'Accepted'];

/** X axis props for a bar chart with one bar group per category: every label shown, slanted to fit. */
export const CATEGORY_AXIS = {
  dataKey: 'category',
  interval: 0,
  angle: -35,
  textAnchor: 'end',
  height: 70,
  fontSize: 11,
};

export const CHART_COLORS = [
  '#e94560',
  '#0f3460',
  '#0a8754',
  '#e97d00',
  '#6c5ce7',
  '#00b894',
  '#fd79a8',
  '#636e72',
];
