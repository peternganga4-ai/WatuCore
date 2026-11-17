import { createContext, useContext, useEffect, useMemo, useState, useCallback } from 'react';
import { authService } from '../services/auth';

const AuthContext = createContext(null);
const STORAGE_KEY = 'hrms.session';
const clearTokens = () => {
  localStorage.removeItem('hrms.access_token');
  localStorage.removeItem('hrms.refresh_token');
  localStorage.removeItem(STORAGE_KEY);
};
function readSession() {
  try { const raw = localStorage.getItem(STORAGE_KEY); return raw ? JSON.parse(raw) : null; }
  catch { return null; }
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => readSession()?.user ?? null);
  const [status, setStatus] = useState(() => localStorage.getItem('hrms.access_token') ? 'restoring' : 'idle');
  const [error, setError] = useState(null);

  useEffect(() => {
    const expired = () => { clearTokens(); setUser(null); setStatus('idle'); };
    const refreshed = (event) => { if (event.detail) setUser(event.detail); };
    window.addEventListener('hrms:session-expired', expired);
    window.addEventListener('hrms:session-refreshed', refreshed);
    return () => {
      window.removeEventListener('hrms:session-expired', expired);
      window.removeEventListener('hrms:session-refreshed', refreshed);
    };
  }, []);

  useEffect(() => {
    if (!localStorage.getItem('hrms.access_token')) { setStatus('idle'); return; }
    let active = true;
    authService.me().then((account) => { if (active) { setUser(account); setStatus('success'); } })
      .catch(() => { if (active) { clearTokens(); setUser(null); setStatus('idle'); } });
    return () => { active = false; };
  }, []);

  useEffect(() => {
    if (user) localStorage.setItem(STORAGE_KEY, JSON.stringify({ user }));
    else localStorage.removeItem(STORAGE_KEY);
  }, [user]);

  const login = useCallback(async (credentials) => {
    setStatus('loading'); setError(null);
    try {
      const result = await authService.login(credentials);
      localStorage.setItem('hrms.access_token', result.accessToken);
      localStorage.setItem('hrms.refresh_token', result.refreshToken);
      const account = await authService.me();
      setUser(account); setStatus('success'); return account;
    } catch (err) { setError(err.message || 'Unable to sign in.'); setStatus('error'); throw err; }
  }, []);

  const register = useCallback(async (payload) => {
    setStatus('loading'); setError(null);
    try { const result = await authService.register(payload); setStatus('success'); return result; }
    catch (err) { setError(err.message || 'Unable to create workspace.'); setStatus('error'); throw err; }
  }, []);

  const logout = useCallback(async () => {
    try { if (localStorage.getItem('hrms.access_token')) await authService.logout(); }
    finally { clearTokens(); setUser(null); setStatus('idle'); }
  }, []);

  const value = useMemo(() => ({ user, isAuthenticated: !!user, role: user?.role ?? null,
    status, isRestoring: status === 'restoring', error, login, register, logout,
    clearError: () => setError(null), setUser }), [user, status, error, login, register, logout]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
}
