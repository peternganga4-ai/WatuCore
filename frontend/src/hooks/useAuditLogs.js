import { useCallback, useEffect, useReducer, useRef, useState } from 'react';
import { adminService } from '../services/admin';
import {
  auditLogsRequest, auditQueryReducer, createDebouncer, INITIAL_QUERY,
} from '../utils/auditLogQuery';
import { createLatestGate, failed, loaded, LOADING } from '../utils/auditLogResult';

/**
 * One page of this company's audit trail, with server-side search, action filter
 * and paging. Search is debounced, and only the newest request may write results,
 * so a slow earlier response can never replace a newer one. Rows stay in memory
 * only: nothing is written to storage, the URL or the console.
 */
export default function useAuditLogs() {
  const [query, dispatch] = useReducer(auditQueryReducer, INITIAL_QUERY);
  const [searchText, setSearchText] = useState('');
  const [attempt, setAttempt] = useState(0);
  const [result, setResult] = useState(LOADING);
  const gate = useRef(null);
  const debouncer = useRef(null);
  if (!gate.current) gate.current = createLatestGate();
  if (!debouncer.current) {
    debouncer.current = createDebouncer((q) => dispatch({ type: 'search', q }));
  }

  useEffect(() => {
    const ticket = gate.current.next();
    setResult(LOADING);
    adminService.companyAuditLogs(auditLogsRequest(query))
      .then((data) => loaded(data))
      .catch((error) => failed(error))
      .then((next) => {
        if (gate.current.isCurrent(ticket)) setResult(next);
      });
  }, [query, attempt]);

  // Leaving the page drops any pending search and any reply still in flight.
  useEffect(() => () => {
    debouncer.current.cancel();
    gate.current.next();
  }, []);

  const search = useCallback((text) => {
    setSearchText(text);
    debouncer.current.call(text);
  }, []);

  const filterAction = useCallback((action) => dispatch({ type: 'action', action }), []);

  // The shared Pagination passes a page number or an updater function.
  const setPage = useCallback((next) => dispatch({
    type: 'page', page: typeof next === 'function' ? next(query.page) : next,
  }), [query.page]);

  const clearFilters = useCallback(() => {
    debouncer.current.cancel();
    setSearchText('');
    dispatch({ type: 'reset' });
  }, []);

  const retry = useCallback(() => setAttempt((n) => n + 1), []);

  return { query, searchText, result, search, filterAction, setPage, clearFilters, retry };
}
