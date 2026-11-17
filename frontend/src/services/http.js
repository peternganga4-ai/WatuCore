import axios from 'axios';

/**
 * Single Axios client for the future Flask REST API.
 * Base URL is configurable so tenants can point at their own deployment.
 * Token persistence is handled here only once a real backend issues tokens —
 * the frontend never pretends to be the authority on identity or permissions.
 */
export const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  timeout: 20000,
  headers: { 'Content-Type': 'application/json' },
});

http.interceptors.request.use((config) => {
  const token = localStorage.getItem('hrms.access_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

let refreshing = null;

function expireSession() {
  localStorage.removeItem('hrms.access_token');
  localStorage.removeItem('hrms.refresh_token');
  localStorage.removeItem('hrms.session');
  window.dispatchEvent(new Event('hrms:session-expired'));
}

http.interceptors.response.use(
  (res) => res,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && original && !original._retried &&
        !original.url?.includes('/auth/login') && !original.url?.includes('/auth/register') &&
        !original.url?.includes('/auth/refresh')) {
      const refreshToken = localStorage.getItem('hrms.refresh_token');
      if (refreshToken) {
        original._retried = true;
        try {
          if (!refreshing) {
            refreshing = axios.post(http.defaults.baseURL + '/auth/refresh', { refreshToken })
              .then((response) => {
                const { accessToken, refreshToken: nextRefresh, user } = response.data;
                localStorage.setItem('hrms.access_token', accessToken);
                if (nextRefresh) localStorage.setItem('hrms.refresh_token', nextRefresh);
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
          if (original.url?.includes('/auth/logout')) {
            original.data = { refreshToken: localStorage.getItem('hrms.refresh_token') };
          }
          return http(original);
        } catch {
          expireSession();
        }
      } else {
        expireSession();
      }
    }
    return Promise.reject({
      status: error.response?.status ?? 0,
      message: error.response?.data?.message || error.message || 'Network request failed',
      errors: error.response?.data?.errors || null,
    });
  }
);

export default http;
