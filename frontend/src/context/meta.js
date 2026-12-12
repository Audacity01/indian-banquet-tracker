import { createContext, useContext } from 'react';

/** { categories, event_types, event_statuses, bid_statuses } from GET /api/meta. */
export const MetaContext = createContext(null);

export function useMeta() {
  const meta = useContext(MetaContext);
  if (!meta) throw new Error('useMeta must be used inside <MetaProvider>');
  return meta;
}
