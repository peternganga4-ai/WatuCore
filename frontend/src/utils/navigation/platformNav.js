// Sidebar sections for the platform operator (super admin).
// Navigation shapes the UI only; the API authorises every request.

export const SUPER_ADMIN_NAV = [
  { label: 'Platform', items: [{ to: '/app/platform', label: 'Platform Overview', icon: 'Globe' }] },
  {
    label: 'Administration',
    items: [
    ],
  },
  {
    label: 'Account',
    items: [
      { to: '/app/notifications', label: 'Notifications', icon: 'Bell', badge: 'notifications' },
      { to: '/app/help', label: 'Help & Support', icon: 'LifeBuoy' },
    ],
  },
];
