import { useCallback, useEffect, useState } from 'react';

/**
 * Loads data with `fetcher` (wrap it in useCallback; a new fetcher means "load again", e.g. when a
 * filter changes) and returns { data, error, loading, reload }.
 *
 * `data` keeps the last result while a reload is in flight, so tables don't flash. State is only
 * set from the promise callbacks, and a response that arrives after the fetcher changed is
 * ignored, so a slow request can never overwrite a newer one.
 */
export function useApiData(fetcher) {
  const [version, setVersion] = useState(0);
  const [result, setResult] = useState({
    fetcher: null,
    version: -1,
    data: undefined,
    error: null,
  });

  useEffect(() => {
    let current = true;
    fetcher().then(
      (data) => current && setResult({ fetcher, version, data, error: null }),
      (error) => current && setResult((prev) => ({ fetcher, version, data: prev.data, error })),
    );
    return () => {
      current = false;
    };
  }, [fetcher, version]);

  const reload = useCallback(() => setVersion((v) => v + 1), []);
  const loading = result.fetcher !== fetcher || result.version !== version;
  return { data: result.data, error: loading ? null : result.error, loading, reload };
}
