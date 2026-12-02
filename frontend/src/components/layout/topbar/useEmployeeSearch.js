import { useEffect, useState } from 'react';
import { employeeService } from '../../../services/employees';

/**
 * Debounced employee lookup (250 ms, at least two characters). Stale responses
 * are ignored so a slow request never overwrites newer results.
 */
export function useEmployeeSearch(query) {
  const [results, setResults] = useState([]);
  useEffect(() => {
    let active = true;
    const term = query.trim();
    if (term.length < 2) {
      setResults([]);
      return () => { active = false; };
    }
    const timer = setTimeout(() => employeeService.list({ q: term, perPage: 5 })
      .then((items) => { if (active) setResults(items.slice(0, 5)); })
      .catch(() => { if (active) setResults([]); }), 250);
    return () => { active = false; clearTimeout(timer); };
  }, [query]);
  return results;
}
