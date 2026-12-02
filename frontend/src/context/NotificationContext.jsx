import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { notificationService } from '../services/notifications';
import { useAuth } from './AuthContext';
import { useRefreshTriggers } from '../hooks/useRefreshTriggers';

const NotificationContext = createContext(null);
// Navigation and tab focus refresh the inbox at most this often (no polling).
const MIN_REFRESH_MS = 15000;

/**
 * Signed-in user's notifications. The unread count comes from the server, so it
 * is exact even when there are more notifications than the list shows.
 */
export function NotificationProvider({ children }) {
  const [items, setItems] = useState([]);
  const [unread, setUnread] = useState(0);
  const [loading, setLoading] = useState(false);
  const { user, status } = useAuth();
  const { pathname } = useLocation();
  const signedIn = Boolean(user) && status === 'success';
  const ticket = useRef(0); // only the newest response is applied
  const lastFetch = useRef(0);

  const refresh = useCallback(async ({ force = false } = {}) => {
    if (!signedIn || (!force && Date.now() - lastFetch.current < MIN_REFRESH_MS)) return;
    lastFetch.current = Date.now();
    const mine = ++ticket.current;
    try {
      const data = await notificationService.inbox();
      if (mine === ticket.current) { setItems(data.items); setUnread(data.unread); }
    } catch {
      // Keep what is on screen; the next refresh will try again.
    }
  }, [signedIn]);

  useEffect(() => {
    ticket.current += 1; // discard responses for a previous user
    lastFetch.current = 0;
    setItems([]);
    setUnread(0);
    if (!signedIn) { setLoading(false); return; }
    setLoading(true);
    refresh({ force: true }).finally(() => setLoading(false));
  }, [user?.id, signedIn, refresh]);

  useRefreshTriggers(refresh, pathname);

  const markRead = useCallback((id) => {
    if (items.some((n) => n.id === id && !n.read)) setUnread((u) => Math.max(0, u - 1));
    setItems((prev) => prev.map((n) => (n.id === id ? { ...n, read: true } : n)));
    notificationService.markRead(id).catch(() => refresh({ force: true }));
  }, [items, refresh]);

  const markAllRead = useCallback(() => {
    setItems((prev) => prev.map((n) => ({ ...n, read: true })));
    setUnread(0);
    notificationService.markAllRead().catch(() => refresh({ force: true }));
  }, [refresh]);

  const remove = useCallback((id) => {
    if (items.some((n) => n.id === id && !n.read)) setUnread((u) => Math.max(0, u - 1));
    setItems((prev) => prev.filter((n) => n.id !== id));
    notificationService.remove(id).catch(() => refresh({ force: true }));
  }, [items, refresh]);

  const push = useCallback((n) => {
    setItems((prev) => [n, ...prev]);
    if (!n.read) setUnread((u) => u + 1);
  }, []);

  const value = useMemo(
    () => ({ items, loading, unreadCount: unread, markRead, markAllRead, remove, push, refresh }),
    [items, loading, unread, markRead, markAllRead, remove, push, refresh]
  );

  return <NotificationContext.Provider value={value}>{children}</NotificationContext.Provider>;
}

export function useNotifications() {
  const ctx = useContext(NotificationContext);
  if (!ctx) throw new Error('useNotifications must be used inside NotificationProvider');
  return ctx;
}
