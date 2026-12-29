import { defineConfig } from '@playwright/test';

const serveApi = process.env.PLAYWRIGHT_API_SERVER === '1';
const phase6 = process.env.PLAYWRIGHT_PHASE6 === '1';
const baseURL = phase6 ? 'http://127.0.0.1:8001' : serveApi ? 'http://127.0.0.1:8000' : 'http://127.0.0.1:3000';

export default defineConfig({
  testDir: './tests/e2e',
  use: {
    baseURL,
    ...(process.env.PLAYWRIGHT_CHANNEL ? { channel: process.env.PLAYWRIGHT_CHANNEL } : {}),
  },
  webServer: {
    command: phase6 ? 'python -m uvicorn tests.e2e_server:app --app-dir ../Backend --host 127.0.0.1 --port 8001' : serveApi ? 'python -m uvicorn app.serve:app --app-dir ../Backend --host 127.0.0.1 --port 8000' : 'npm run dev -- --hostname 127.0.0.1',
    url: baseURL,
    reuseExistingServer: phase6 ? false : !process.env.CI,
    timeout: 120000,
  },
});
