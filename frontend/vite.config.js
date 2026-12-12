import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

// The dev server proxies the API, so the browser only ever talks to one origin. Point it at
// another backend with API_PROXY_TARGET (for example http://localhost:8001 for the Docker
// "lite" profile).
const apiTarget = process.env.API_PROXY_TARGET || 'http://localhost:8000';

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': apiTarget,
      '/health': apiTarget,
    },
  },
  test: {
    environment: 'jsdom',
    setupFiles: ['./src/test/setup.js'],
    coverage: {
      provider: 'v8',
      include: ['src/**/*.{js,jsx}'],
      exclude: ['src/main.jsx', 'src/test/**', 'src/**/*.test.{js,jsx}'],
      reporter: ['text', 'json-summary'],
    },
  },
});
