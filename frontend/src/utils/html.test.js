// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { escapeHtml } from './html.js';

test('escapes every HTML-significant character', () => {
  assert.equal(escapeHtml(`&<>"'`), '&amp;&lt;&gt;&quot;&#39;');
});

test('a script payload in a name becomes inert text', () => {
  const payload = '<img src=x onerror=alert(document.domain)>';
  const escaped = escapeHtml(payload);
  assert.ok(!escaped.includes('<') && !escaped.includes('>'));
  assert.equal(escaped, '&lt;img src=x onerror=alert(document.domain)&gt;');
});

test('closing the title tag is neutralised', () => {
  assert.equal(escapeHtml('</title><script>x()</script>'), '&lt;/title&gt;&lt;script&gt;x()&lt;/script&gt;');
});

test('ordinary names, numbers and empty values are preserved', () => {
  assert.equal(escapeHtml('Ng’ang’a Wanjiru-Otieno'), 'Ng’ang’a Wanjiru-Otieno');
  assert.equal(escapeHtml(1500), '1500');
  assert.equal(escapeHtml(null), '');
  assert.equal(escapeHtml(undefined), '');
});
