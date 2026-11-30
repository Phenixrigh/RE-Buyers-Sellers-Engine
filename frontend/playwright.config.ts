import { defineConfig } from '@playwright/test';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
const dataDir = mkdtempSync(join(tmpdir(), 're-engine-e2e-'));
const quote = (s: string) => "'" + s.replaceAll("'", "'\"'\"'") + "'";
export default defineConfig({
  testDir: './tests', testMatch: '**/*.spec.ts', workers: 1,
  use: { baseURL: 'http://127.0.0.1:5173', headless: true,
    launchOptions: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE ? { executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE } : {} },
  webServer: [
    { command: `RE_DATA_DIR=${quote(dataDir)} .venv/bin/python -m scripts.ingest --demo && RE_DATA_DIR=${quote(dataDir)} .venv/bin/python -m scripts.jobs enqueue-verify && RE_DATA_DIR=${quote(dataDir)} .venv/bin/python -m scripts.jobs work && RE_DATA_DIR=${quote(dataDir)} .venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000`, cwd: '..', url: 'http://127.0.0.1:8000/api/v1/health', reuseExistingServer: false },
    { command: 'npm run dev -- --strictPort', url: 'http://127.0.0.1:5173', reuseExistingServer: false },
  ],
});
