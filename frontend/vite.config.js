import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { buildCsp } from './csp.config.js';

// `vite preview` serves the production build with the CSP so it can be checked
// locally. Report-Only by default (mirrors the rollout); CSP_ENFORCE=1 enforces it.
// The dev server gets no CSP: Vite's hot reload relies on inline scripts.
const cspHeader = process.env.CSP_ENFORCE === '1'
  ? 'Content-Security-Policy'
  : 'Content-Security-Policy-Report-Only';

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    strictPort: true,
    host: true,
    // Local Flask API; set VITE_API_PROXY_TARGET to point the dev server elsewhere.
    proxy: {
      '/api': { target: process.env.VITE_API_PROXY_TARGET || 'http://127.0.0.1:5001', changeOrigin: true },
    },
  },
  preview: {
    headers: {
      [cspHeader]: buildCsp(),
      'X-Content-Type-Options': 'nosniff',
      'X-Frame-Options': 'DENY',
      'Referrer-Policy': 'no-referrer',
    },
  },
});
