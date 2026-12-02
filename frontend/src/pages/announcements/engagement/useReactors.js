import { useCallback, useEffect, useState } from 'react';
import { engagementService } from '../../../services/engagement';

const TICK_MS = 60 * 1000;

/**
 * Who reacted to one announcement, loaded while the popup is open. `version`
 * changes whenever the caller adds or removes a reaction, which reloads the
 * list; `now` ticks every minute so "2 minutes ago" stays current without a reload.
 */
export function useReactors(announcementId, open, version, onCounts) {
  const [state, setState] = useState({ data: null, loading: false, error: null });
  const [now, setNow] = useState(() => new Date());

  const load = useCallback(() => {
    let alive = true;
    setState((prev) => ({ ...prev, loading: true, error: null }));
    engagementService.reactors(announcementId).then((data) => {
      if (!alive) return;
      setState({ data, loading: false, error: null });
      onCounts?.({ counts: data.counts, mine: data.mine }); // keep the bar's counts in step
    }).catch((err) => alive && setState({
      data: null, loading: false, error: err?.message || 'Reactions could not be loaded.',
    }));
    return () => { alive = false; };
  }, [announcementId, onCounts]);

  useEffect(() => (open ? load() : undefined), [open, version, load]);
  useEffect(() => {
    if (!open) return undefined;
    setNow(new Date());
    const timer = setInterval(() => setNow(new Date()), TICK_MS);
    return () => clearInterval(timer);
  }, [open]);

  return { ...state, now, reload: load };
}
