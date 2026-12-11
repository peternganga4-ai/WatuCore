/**
 * Query state for the company audit log: page, search and action filter.
 * Pure, so paging, filtering and debouncing are tested without React.
 * The API scopes rows to the signed-in user's company; no company id is held here.
 */

// The API's own default page size (PaginationSchema per_page = 25).
export const PAGE_SIZE = 25;
export const SEARCH_DELAY_MS = 350;

/**
 * Action filters: each value is a prefix the API matches against the stored action
 * (`<area>.<event>`), checked against the actions the backend records. Recruitment
 * is left out because its events span job., interview. and application.
 */
export const ACTION_FILTERS = [
  { label: 'Attendance', value: 'attendance.' },
  { label: 'Leave', value: 'leave.' },
  { label: 'Employees', value: 'employee.' },
  { label: 'Payroll', value: 'payroll.' },
  { label: 'Documents', value: 'document.' },
  { label: 'Performance reviews', value: 'performance.' },
  { label: 'User accounts', value: 'user.' },
  { label: 'Sign-in and security', value: 'auth.' },
  { label: 'Announcements', value: 'announcement.' },
];

export const INITIAL_QUERY = Object.freeze({ page: 1, q: '', action: '' });

const knownAction = (value) => ACTION_FILTERS.some((filter) => filter.value === value);

/** Search and filter changes go back to page 1; an unchanged value keeps the same state. */
export function auditQueryReducer(state, event) {
  switch (event.type) {
    case 'search': {
      const q = typeof event.q === 'string' ? event.q.trim() : '';
      return q === state.q ? state : { ...state, q, page: 1 };
    }
    case 'action': {
      const action = knownAction(event.action) ? event.action : '';
      return action === state.action ? state : { ...state, action, page: 1 };
    }
    case 'page': {
      const page = Number.isInteger(event.page) && event.page > 0 ? event.page : 1;
      return page === state.page ? state : { ...state, page };
    }
    case 'reset':
      return state.q || state.action || state.page !== 1 ? INITIAL_QUERY : state;
    default:
      return state;
  }
}

/** The service filters for one query; empty values are dropped by the request builder. */
export function auditLogsRequest(query) {
  return { page: query.page, perPage: PAGE_SIZE, q: query.q, action: query.action };
}

export const actionLabel = (value) =>
  ACTION_FILTERS.find((filter) => filter.value === value)?.label || '';

export const actionValue = (label) =>
  ACTION_FILTERS.find((filter) => filter.label === label)?.value || '';

/** Calls `fn` once input has been quiet for `delay` ms; `cancel` drops a pending call. */
export function createDebouncer(fn, delay = SEARCH_DELAY_MS) {
  let timer = null;
  const cancel = () => {
    clearTimeout(timer);
    timer = null;
  };
  const call = (value) => {
    cancel();
    timer = setTimeout(() => {
      timer = null;
      fn(value);
    }, delay);
  };
  return { call, cancel };
}
