import { useCallback, useEffect, useRef, useState } from 'react';

/**
 * Loads data from a service function and exposes {data, loading, error, reload}.
 *
 * Every page loads API data through this one shape, so loading and error states
 * look the same everywhere.
 * `deps` behaves like useEffect deps and triggers a refetch when it changes.
 */
export default function useAsync(fn, deps = [], initial = null) {
  const [data, setData] = useState(initial);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const fnRef = useRef(fn);
  // reload() always calls the latest function, so it sees current props and state.
  fnRef.current = fn;
  // Results arriving after unmount are dropped, so a slow request never updates a closed page.
  const aliveRef = useRef(true);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await fnRef.current();
      if (aliveRef.current) setData(result);
    } catch (err) {
      if (aliveRef.current) setError(err?.message || 'Unable to load data.');
    } finally {
      if (aliveRef.current) setLoading(false);
    }
  }, []);

  useEffect(() => {
    aliveRef.current = true;
    load();
    return () => {
      aliveRef.current = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);

  return { data, setData, loading, error, reload: load };
}

/**
 * Small helper for one-off async actions (submit, approve, delete).
 * Pass the async function; call `run(args)` to execute it.
 * `pending` is 'action' while it runs, so `loading={pending === 'action'}` just works.
 */
export function useAction(fn) {
  const [pending, setPending] = useState(null);
  const [error, setError] = useState(null);

  const run = useCallback(
    async (...args) => {
      setPending('action');
      setError(null);
      try {
        return await fn(...args);
      } catch (err) {
        setError(err?.message || 'The action could not be completed.');
        // Re-thrown so each caller decides how to report it; `error` only mirrors the message.
        throw err;
      } finally {
        setPending(null);
      }
    },
    [fn]
  );

  return { pending, error, run, isPending: (key) => pending === (key || 'action') };
}
