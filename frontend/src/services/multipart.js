/**
 * Request options for a FormData upload. The shared client defaults to a JSON
 * Content-Type, which makes Axios serialise FormData as JSON; declaring
 * multipart keeps the file, and Axios lets the browser add the boundary.
 */
export const MULTIPART = { headers: { 'Content-Type': 'multipart/form-data' } };

/** FormData with `file` plus every non-empty field as a string. */
export function uploadForm(file, fields = {}) {
  const form = new FormData();
  form.append('file', file);
  Object.entries(fields).forEach(([key, value]) => {
    if (value != null && value !== '') form.append(key, String(value));
  });
  return form;
}
