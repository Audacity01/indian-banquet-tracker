import ErrorState from '../components/ErrorState';
import Spinner from '../components/Spinner';
import { useApiData } from '../hooks/useApiData';
import { getMeta } from '../services/api';
import { MetaContext } from './meta';

/** Loads the vocabularies once; the pages render only after they arrive. */
export default function MetaProvider({ children }) {
  const { data, error, reload } = useApiData(getMeta);

  if (error && !data) {
    return (
      <ErrorState
        message="Could not reach the API. Is the backend running on port 8000?"
        onRetry={reload}
      />
    );
  }
  if (!data) return <Spinner />;
  return <MetaContext.Provider value={data}>{children}</MetaContext.Provider>;
}
