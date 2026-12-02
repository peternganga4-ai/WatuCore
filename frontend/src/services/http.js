import axios from 'axios';

/**
 * Single Axios client for the Flask REST API (VITE_API_BASE_URL, default /api/v1).
 * The access token is sent as a Bearer header. The refresh token is an httpOnly
 * cookie (scoped to /api/v1/auth) that JavaScript can never read; the browser
 * sends it on refresh/logout. X-Requested-With is required by the API on those
 * calls as a CSRF defence. The frontend is never the authority on identity.
 */
export const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  timeout: 20000,
  headers: { 'Content-Type': 'application/json', 'X-Requested-With': 'XMLHttpRequest' },
  withCredentials: true,
});

http.interceptors.request.use((config) => {
  const token = localStorage.getItem('hrms.access_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

let refreshing = null;

function expireSession() {
  localStorage.removeItem('hrms.access_token');
  localStorage.removeItem('hrms.refresh_token'); // legacy key from before the cookie
  localStorage.removeItem('hrms.session');
  window.dispatchEvent(new Event('hrms:session-expired'));
}

http.interceptors.response.use(
  (res) => res,
  async (error) => {
    const original = error.config;
    // A 401 from login, register or refresh is final; retrying those would loop.
    if (error.response?.status === 401 && original && !original._retried &&
        !original.url?.includes('/auth/login') && !original.url?.includes('/auth/register') &&
        !original.url?.includes('/auth/refresh')) {
      if (localStorage.getItem('hrms.access_token')) {
        original._retried = true;
        try {
          if (!refreshing) {
            // One refresh at a time; the browser attaches the httpOnly cookie itself.
            refreshing = axios.post(http.defaults.baseURL + '/auth/refresh', null, {
              withCredentials: true, headers: { 'X-Requested-With': 'XMLHttpRequest' },
            })
              .then((response) => {
                const { accessToken, user } = response.data;
                localStorage.setItem('hrms.access_token', accessToken);
                if (user) {
                  localStorage.setItem('hrms.session', JSON.stringify({ user }));
                  window.dispatchEvent(new CustomEvent('hrms:session-refreshed', { detail: user }));
                }
                return accessToken;
              })
              .finally(() => { refreshing = null; });
          }
          const accessToken = await refreshing;
          original.headers = original.headers || {};
          original.headers.Authorization = 'Bearer ' + accessToken;
          return http(original);
        } catch {
          expireSession();
        }
      } else {
        expireSession();
      }
    }
    // Callers always receive one error shape: { status, message, errors }.
    return Promise.reject({
      status: error.response?.status ?? 0,
      message: error.response?.data?.message || error.message || 'Network request failed',
      errors: error.response?.data?.errors || null,
    });
  }
);

export default http;
