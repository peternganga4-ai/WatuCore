/**
 * Content-Security-Policy for the Watucore frontend.
 *
 * Single source for `vite preview` (local verification of the production
 * build); deploy/nginx.conf.example carries the same policy as an HTTP header.
 * Rolled out as Report-Only first, then enforced once no violations appear.
 *
 * - script-src 'self': the build has no inline scripts and no eval, so only our
 *   own bundles run. This also blocks script injected into the payslip print
 *   window (a blank popup inherits this policy): defence in depth behind escaping.
 * - style-src 'unsafe-inline': needed by the print window's <style> block and
 *   style="" attributes. Inline styles cannot run code; remove this once print
 *   styles move to a stylesheet (Stage 5C).
 * - Google Fonts: stylesheet from fonts.googleapis.com, files from fonts.gstatic.com.
 * - connect-src 'self': the API is served from the same origin (/api).
 */
export const CSP_DIRECTIVES = {
  'default-src': ["'self'"],
  'script-src': ["'self'"],
  'style-src': ["'self'", "'unsafe-inline'", 'https://fonts.googleapis.com'],
  'font-src': ["'self'", 'https://fonts.gstatic.com'],
  'img-src': ["'self'", 'data:', 'blob:'],
  'connect-src': ["'self'"],
  'object-src': ["'none'"],
  'base-uri': ["'self'"],
  'form-action': ["'self'"],
  'frame-ancestors': ["'none'"],
};

/**
 * Builds the header value. upgrade-insecure-requests is for HTTPS deployments
 * only: on a plain-http local preview it would break every request.
 */
export function buildCsp({ upgradeInsecureRequests = false } = {}) {
  const parts = Object.entries(CSP_DIRECTIVES).map(([name, values]) => `${name} ${values.join(' ')}`);
  if (upgradeInsecureRequests) parts.push('upgrade-insecure-requests');
  return parts.join('; ');
}
