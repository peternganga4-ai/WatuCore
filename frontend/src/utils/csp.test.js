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

const readVercel = async () => {
  const { readFile } = await import('node:fs/promises');
  return JSON.parse(await readFile(new URL('../../vercel.json', import.meta.url), 'utf8'));
};

test('the Vercel config carries exactly this policy and the baseline headers', async () => {
  const all = (await readVercel()).headers.find((h) => h.source === '/(.*)').headers;
  const value = (key) => all.find((h) => h.key === key)?.value;
  const csp = value('Content-Security-Policy') ?? value('Content-Security-Policy-Report-Only');
  assert.equal(csp, buildCsp({ upgradeInsecureRequests: true }));
  assert.equal(value('X-Content-Type-Options'), 'nosniff');
  assert.equal(value('X-Frame-Options'), 'DENY');
  assert.equal(value('Referrer-Policy'), 'no-referrer');
});

test('Vercel proxies /api to the HTTPS API first, then falls back to the SPA', async () => {
  const [api, spa, ...rest] = (await readVercel()).rewrites;
  assert.equal(rest.length, 0);
  assert.equal(api.source, '/api/:path*');
  assert.match(api.destination, /^https:\/\/[^/]+\/api\/:path\*$/);
  assert.equal(spa.destination, '/index.html');
  const fallback = new RegExp(`^${spa.source}$`);
  for (const path of ['/employees/12', '/payroll', '/login']) assert.ok(fallback.test(path), path);
  for (const path of ['/api/v1/auth/login', '/assets/index.js']) assert.ok(!fallback.test(path), path);
});
