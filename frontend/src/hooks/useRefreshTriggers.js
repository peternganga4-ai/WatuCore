import { useEffect } from 'react';

/**
 * Calls `refresh()` after in-app navigation (when `pathname` changes) and when
 * the window regains focus or the tab becomes visible again. One listener pair
 * per mount, removed on unmount; `refresh` is expected to throttle itself.
 */
export function useRefreshTriggers(refresh, pathname) {
  useEffect(() => {
    refresh();
  }, [pathname, refresh]);

  useEffect(() => {
    const onFocus = () => refresh();
    const onVisible = () => { if (document.visibilityState === 'visible') refresh(); };
    window.addEventListener('focus', onFocus);
    document.addEventListener('visibilitychange', onVisible);
    return () => {
      window.removeEventListener('focus', onFocus);
      document.removeEventListener('visibilitychange', onVisible);
    };
  }, [refresh]);
}
