import { useCallback, useEffect, useState } from 'react';
import { engagementService } from '../../../services/engagement';

/**
 * One announcement's reactions and the caller's read/acknowledgement receipt.
 * Viewing the card records it as read; the API keeps the first read time, and its
 * answer also tells us whether this user has already acknowledged.
 */
export function useEngagement(item, toast) {
  const [reactions, setReactions] = useState(null);
  const [receipt, setReceipt] = useState(null);
  const [busy, setBusy] = useState(false);
  const [version, setVersion] = useState(0); // bumps on every saved reaction change

  useEffect(() => {
    let alive = true;
    engagementService.reactions(item.id).then((data) => alive && setReactions(data))
      .catch(() => alive && setReactions(null));
    engagementService.markRead(item.id).then((data) => alive && setReceipt(data))
      .catch(() => alive && setReceipt(null));
    return () => { alive = false; };
  }, [item.id]);

  const guarded = async (fn, failure) => {
    if (busy) return;
    setBusy(true);
    try {
      await fn();
    } catch (err) {
      toast.error(err?.message || failure);
    } finally {
      setBusy(false);
    }
  };
  const react = (name) => guarded(async () => {
    const next = reactions?.mine === name ? null : name; // clicking again removes it
    setReactions(await engagementService.react(item.id, next));
    setVersion((v) => v + 1);
  }, 'Your reaction could not be saved.');
  const acknowledge = () => guarded(async () => {
    setReceipt(await engagementService.acknowledge(item.id));
    toast.success('Thanks — your acknowledgement was recorded.');
  }, 'Your acknowledgement could not be saved.');

  // The reactor list reports fresh counts (other people may have reacted meanwhile).
  const syncCounts = useCallback((latest) => setReactions(latest), []);

  return { reactions, receipt, busy, version, react, acknowledge, syncCounts };
}
