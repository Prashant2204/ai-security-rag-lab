import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
import { defineConfig } from 'vitest/config';

export default defineConfig({
  plugins: [react(), tailwindcss()],
  // Local-only same-origin API access; no CORS or backend policy changes.
  server: {
    proxy: {
      '/health': { target: 'http://127.0.0.1:8000' },
      '/ready': { target: 'http://127.0.0.1:8000' },
      '/api/v1/questions': { target: 'http://127.0.0.1:8000', timeout: 75000 },
      '/api/v1/analytics': { target: 'http://127.0.0.1:8000' },
    },
  },
  test: {
    environment: 'jsdom',
    include: ['src/**/*.test.tsx'],
  },
});
