/**
 * Neutralise spreadsheet formulas in exported text (CSV/formula injection).
 *
 * A cell starting with = + - @ (or a tab / carriage return) runs as a formula
 * in Excel, LibreOffice and Google Sheets, so employee-entered text could leak
 * data when HR opens an export. Mirrors backend/app/utils/csv_safety.py.
 */

// Formula triggers, including full-width forms some spreadsheet apps accept.
const FORMULA_PREFIXES = new Set(['=', '+', '-', '@', '＝', '＋', '－', '＠']);
// Control characters, spaces and invisible characters a spreadsheet may skip.
// eslint-disable-next-line no-control-regex
const IGNORED_LEADING = /^[\u0000- \u007f ​﻿]+/;
const PLAIN_NUMBER = /^[+-]?\d[\d,]*(\.\d+)?$/;

/**
 * Returns the value made safe for a spreadsheet cell. Numbers and plain
 * numeric text (e.g. "-1500") are left unchanged so negative amounts stay numeric.
 */
export function csvSafe(value) {
  if (typeof value !== 'string' || value === '') return value;
  // A leading tab, carriage return or newline is itself a trigger, even before a number.
  if (['\t', '\r', '\n'].includes(value[0])) return `'${value}`;
  const meaningful = value.replace(IGNORED_LEADING, '');
  if (PLAIN_NUMBER.test(meaningful.trimEnd())) return value;
  if (meaningful && FORMULA_PREFIXES.has(meaningful[0])) return `'${value}`;
  return value;
}
