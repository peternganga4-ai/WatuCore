const HTML_ESCAPES = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };

/**
 * Escape text for insertion into an HTML string.
 *
 * Use for every value placed into markup built as a string (e.g. print views).
 * Those windows share the app's origin, so unescaped data such as an employee
 * name could run script with access to the signed-in user's session.
 */
export function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>"']/g, (char) => HTML_ESCAPES[char]);
}
