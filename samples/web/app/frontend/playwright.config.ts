import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

import { defineConfig, devices } from "@playwright/test";

// Every run gets an empty database. Workers inherit the variable, so all share one folder.
process.env.E2E_DATA ??= mkdtempSync(join(tmpdir(), "notes-e2e-"));
const databaseUrl = `sqlite:///${join(process.env.E2E_DATA, "e2e.db").replaceAll("\\", "/")}`;

const API = "http://127.0.0.1:8100";
export const APP = "http://127.0.0.1:3100";
export const APP_WITHOUT_API = "http://127.0.0.1:3101";

export default defineConfig({
  testDir: "e2e",
  forbidOnly: !!process.env.CI,
  reporter: [["list"], ["html", { open: "never" }]],
  use: {
    baseURL: APP,
    screenshot: "on",
    trace: "retain-on-failure",
    video: "retain-on-failure",
  },
  projects: [
    { name: "desktop", use: { ...devices["Desktop Chrome"] } },
    { name: "phone", use: { ...devices["Pixel 5"] } },
  ],
  webServer: [
    {
      command:
        "uv run alembic upgrade head && uv run uvicorn notes_api.main:app --port 8100 --log-level warning",
      cwd: "../backend",
      env: { DATABASE_URL: databaseUrl },
      url: `${API}/health`,
      reuseExistingServer: false,
    },
    {
      command: "pnpm exec next start --hostname 127.0.0.1 --port 3100",
      env: { API_URL: API },
      url: APP,
      reuseExistingServer: false,
    },
    {
      // Nothing listens on port 8199, so this copy shows what users see when the API is down.
      command: "pnpm exec next start --hostname 127.0.0.1 --port 3101",
      env: { API_URL: "http://127.0.0.1:8199" },
      url: APP_WITHOUT_API,
      reuseExistingServer: false,
    },
  ],
});
