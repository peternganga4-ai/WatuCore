// Run from frontend/: node --test 'src/**/*.test.js'  (Node's built-in runner, no packages)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { buildCsp, CSP_DIRECTIVES } from '../../csp.config.js';

test('scripts are limited to our own origin: no inline scripts, no eval', () => {
  assert.deepEqual(CSP_DIRECTIVES['script-src'], ["'self'"]);
  assert.ok(!buildCsp().includes("'unsafe-eval'"));
});

test('framing, plugins and foreign form posts are blocked', () => {
  const csp = buildCsp();
  const required = ["frame-ancestors 'none'", "object-src 'none'", "form-action 'self'", "base-uri 'self'"];
  for (const directive of required) {
    assert.ok(csp.includes(directive), directive);
  }
});

test('Google Fonts and the same-origin API are allowed', () => {
  assert.ok(CSP_DIRECTIVES['style-src'].includes('https://fonts.googleapis.com'));
  assert.ok(CSP_DIRECTIVES['font-src'].includes('https://fonts.gstatic.com'));
  assert.deepEqual(CSP_DIRECTIVES['connect-src'], ["'self'"]);
});

test('upgrade-insecure-requests is opt-in (HTTPS deployments only)', () => {
  assert.ok(!buildCsp().includes('upgrade-insecure-requests'));
  assert.ok(buildCsp({ upgradeInsecureRequests: true }).endsWith('upgrade-insecure-requests'));
});

test('the nginx reference config carries exactly this policy', async () => {
  const { readFile } = await import('node:fs/promises');
  const nginx = await readFile(new URL('../../../deploy/nginx.conf.example', import.meta.url), 'utf8');
  const header = nginx.match(/add_header Content-Security-Policy(?:-Report-Only)? "([^"]+)"/);
  assert.ok(header, 'CSP header present in nginx example');
  assert.equal(header[1], buildCsp({ upgradeInsecureRequests: true }));
});
