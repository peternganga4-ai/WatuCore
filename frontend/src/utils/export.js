// Exports are built in the browser from data the user can already see; every CSV
// cell passes through csvSafe to block spreadsheet formula injection.
import { csvSafe } from './csvSafety';
import { escapeHtml } from './html';

export function exportToCsv(filename, rows, columns) {
  const cols = columns || Object.keys(rows[0] || {});
  const escape = (v) => `"${String(csvSafe(v) ?? '').replace(/"/g, '""')}"`;
  const csv = [
    cols.map(escape).join(','),
    ...rows.map((row) => cols.map((c) => escape(typeof c === 'function' ? c(row) : row[c])).join(',')),
  ].join('\n');
  const blob = new Blob([`\uFEFF${csv}`], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename.endsWith('.csv') ? filename : `${filename}.csv`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

/**
 * Opens a print view. `bodyHtml` is trusted markup: callers must pass every
 * data value through escapeHtml() first. The title is escaped here.
 */
export function printDocument(title, bodyHtml) {
  const win = window.open('', '_blank', 'width=900,height=1000');
  if (!win) return false;
  win.document.write(`<!doctype html><html><head><title>${escapeHtml(title)}</title>
  <style>
    body{font-family:Inter,system-ui,sans-serif;color:#171442;padding:40px;line-height:1.55}
    h1{color:#241B63;font-size:22px;margin:0 0 4px} h2{font-size:15px;margin:24px 0 8px;color:#5B2BEF}
    table{width:100%;border-collapse:collapse;margin-top:12px;font-size:13px}
    th{text-align:left;background:#F0ECFF;padding:8px;color:#241B63}
    td{padding:8px;border-bottom:1px solid #ECE9F6}
    .muted{color:#77758F;font-size:12px}
  </style></head><body>${bodyHtml}</body></html>`);
  win.document.close();
  win.focus();
  setTimeout(() => win.print(), 350);
  return true;
}
