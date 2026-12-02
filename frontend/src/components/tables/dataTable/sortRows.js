/**
 * Sorts rows by a column (display only). Empty values always sort last; numbers
 * compare numerically, everything else as locale-aware text.
 */
export function sortRows(rows, columns, sort) {
  if (!sort.key) return rows;
  const col = columns.find((c) => c.key === sort.key);
  const get = col?.sortValue || ((r) => r[sort.key]);
  return [...rows].sort((a, b) => {
    const av = get(a);
    const bv = get(b);
    if (av == null) return 1;
    if (bv == null) return -1;
    if (typeof av === 'number' && typeof bv === 'number') return sort.dir === 'asc' ? av - bv : bv - av;
    return sort.dir === 'asc'
      ? String(av).localeCompare(String(bv))
      : String(bv).localeCompare(String(av));
  });
}
