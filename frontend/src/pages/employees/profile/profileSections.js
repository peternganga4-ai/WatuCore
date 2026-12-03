/**
 * Secondary profile sections (attendance, leave, reviews) are role-scoped by the API.
 * A 403 for one of them hides that tab instead of failing the whole profile; any other
 * error still fails the page so real outages are not hidden as empty lists.
 */
export function sectionResult(settled) {
  if (settled.status === 'fulfilled') return { rows: settled.value || [], allowed: true };
  if (settled.reason?.status === 403) return { rows: [], allowed: false };
  throw settled.reason;
}

/** Tabs whose section the caller may not read are left out. */
export function visibleTabs(tabs, allowed = {}) {
  return tabs.filter((t) => allowed[t.value] !== false);
}
