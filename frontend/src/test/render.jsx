import { render } from '@testing-library/react';
import { MetaContext } from '../context/meta';
import { ToastContext } from '../context/toast';

/** The vocabularies GET /api/meta returns. */
export const META = {
  categories: ['Catering', 'Decoration', 'Venue', 'Other'],
  event_types: ['Wedding', 'Reception', 'Other'],
  event_statuses: ['Planning', 'Confirmed', 'In Progress', 'Completed', 'Cancelled'],
  bid_statuses: ['Pending', 'Negotiating', 'Accepted', 'Rejected'],
};

/** Renders a page with the providers it needs; `toast` records every toast shown. */
export function renderPage(ui, { toast = () => {} } = {}) {
  return render(
    <MetaContext.Provider value={META}>
      <ToastContext.Provider value={toast}>{ui}</ToastContext.Provider>
    </MetaContext.Provider>,
  );
}
