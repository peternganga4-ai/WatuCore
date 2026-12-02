/**
 * Tabs for the "who reacted" popup: "All" first, then one tab per reaction that
 * has at least one person, in the API's reaction order. The API sends people
 * newest first, and that order is kept inside every tab.
 */
export function reactorTabs(data, order) {
  const counts = data?.counts || {};
  const used = order.filter((name) => counts[name] > 0);
  return [{ value: 'all', count: data?.total ?? 0 },
    ...used.map((name) => ({ value: name, count: counts[name] }))];
}

export function reactorsFor(data, tab) {
  const people = data?.reactors || [];
  return tab === 'all' ? people : people.filter((person) => person.reaction === tab);
}

/** Keep the chosen tab only while it still has people (someone may have just un-reacted). */
export function validTab(tabs, tab) {
  return tabs.some((item) => item.value === tab) ? tab : 'all';
}
