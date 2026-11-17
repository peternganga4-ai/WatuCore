import { createContext, useContext, useEffect, useMemo, useState } from 'react';
import { useAuth } from './AuthContext';
import http from '../services/http';

const TenantContext = createContext(null);
const PLATFORM = { id: null, name: 'Platform workspace', plan: 'Platform', currency: 'KES' };
export function TenantProvider({ children }) {
  const { user, isAuthenticated } = useAuth();
  const [org, setOrg] = useState(PLATFORM);
  useEffect(() => {
    let active = true;
    if (!isAuthenticated || !user?.orgId) { setOrg(PLATFORM); return () => { active = false; }; }
    http.get('/settings/organisation').then(({ data }) => { if (active) setOrg(data); })
      .catch(() => { if (active) setOrg({ ...PLATFORM, name: user.organisationName || 'Organisation' }); });
    return () => { active = false; };
  }, [isAuthenticated, user?.orgId, user?.organisationName]);
  const value = useMemo(() => ({ org, organizations: [org], switchOrg: () => {},
    updateOrg: (patch) => setOrg((prev) => ({ ...prev, ...patch })), isMultiTenantReady: true }), [org]);
  return <TenantContext.Provider value={value}>{children}</TenantContext.Provider>;
}
export function useTenant() {
  const ctx = useContext(TenantContext);
  if (!ctx) throw new Error('useTenant must be used inside TenantProvider');
  return ctx;
}
