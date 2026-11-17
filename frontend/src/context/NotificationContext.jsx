import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { notificationService } from '../services/notifications';
import { useAuth } from './AuthContext';

const NotificationContext = createContext(null);

export function NotificationProvider({ children }) {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(false);
  const { user, status } = useAuth();
  useEffect(() => {
    let alive = true;
    if (!user || status !== 'success') {
      setItems([]);
      setLoading(false);
      return () => { alive = false; };
    }
    setLoading(true);
    notificationService.list()
      .then((data) => { if (alive) setItems(data); })
      .catch(() => { if (alive) setItems([]); })
      .finally(() => { if (alive) setLoading(false); });
    return () => { alive = false; };
  }, [user?.id, status]);

  const unreadCount = useMemo(() => items.filter((n) => !n.read).length, [items]);

  const markRead = useCallback((id) => {
    setItems((prev) => prev.map((n) => (n.id === id ? { ...n, read: true } : n)));
    notificationService.markRead(id).catch(() => {});
  }, []);

  const markAllRead = useCallback(() => {
    setItems((prev) => prev.map((n) => ({ ...n, read: true })));
    notificationService.markAllRead().catch(() => {});
  }, []);

  const remove = useCallback((id) => {
    setItems((prev) => prev.filter((n) => n.id !== id));
    notificationService.remove(id).catch(() => {});
  }, []);

  const push = useCallback((n) => setItems((prev) => [n, ...prev]), []);

  const value = useMemo(
    () => ({ items, loading, unreadCount, markRead, markAllRead, remove, push }),
    [items, loading, unreadCount, markRead, markAllRead, remove, push]
  );

  return <NotificationContext.Provider value={value}>{children}</NotificationContext.Provider>;
}

export function useNotifications() {
  const ctx = useContext(NotificationContext);
  if (!ctx) throw new Error('useNotifications must be used inside NotificationProvider');
  return ctx;
}
