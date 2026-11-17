import { createContext, useCallback, useContext, useMemo, useState } from 'react';

const UIContext = createContext(null);
let seq = 0;

export function UIProvider({ children }) {
  const [toasts, setToasts] = useState([]);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const push = useCallback((type, message, title) => {
    const id = ++seq;
    setToasts((t) => [...t, { id, type, message, title }]);
    setTimeout(() => setToasts((t) => t.filter((x) => x.id !== id)), 4200);
  }, []);

  const toast = useMemo(
    () => ({
      success: (message, title = 'Done') => push('success', message, title),
      error: (message, title = 'Something went wrong') => push('error', message, title),
      info: (message, title = 'Heads up') => push('info', message, title),
      warning: (message, title = 'Notice') => push('warning', message, title),
    }),
    [push]
  );

  const dismiss = useCallback((id) => setToasts((t) => t.filter((x) => x.id !== id)), []);

  const value = useMemo(
    () => ({ toasts, toast, dismiss, sidebarOpen, setSidebarOpen }),
    [toasts, toast, dismiss, sidebarOpen]
  );

  return <UIContext.Provider value={value}>{children}</UIContext.Provider>;
}

export function useUI() {
  const ctx = useContext(UIContext);
  if (!ctx) throw new Error('useUI must be used inside UIProvider');
  return ctx;
}
