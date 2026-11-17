import { AuthProvider } from './AuthContext';
import { TenantProvider } from './TenantContext';
import { UIProvider } from './UIContext';
import { NotificationProvider } from './NotificationContext';
export default function AppProviders({ children }) {
  return <AuthProvider><TenantProvider><UIProvider><NotificationProvider>{children}</NotificationProvider></UIProvider></TenantProvider></AuthProvider>;
}
