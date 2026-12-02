/**
 * Inclusive calendar days between two ISO dates, for the request preview and the
 * notice-period hint only. The backend counts the chargeable leave days.
 */
export function daysBetween(a, b) {
  if (!a || !b) return 0;
  const diff = Math.round((new Date(b) - new Date(a)) / 86400000) + 1;
  return diff > 0 ? diff : 0;
}

export const today = () => new Date().toISOString().slice(0, 10);
