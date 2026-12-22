import { defineConfig, devices } from "@playwright/test";

const baseURL = process.env.ATLAS_E2E_URL ?? "http://localhost:3000";
// Optional: a Chromium binary to use instead of Playwright's download (for containers with a pre-installed browser).
const executablePath = process.env.ATLAS_E2E_CHROMIUM;
const browser = executablePath ? { launchOptions: { executablePath } } : process.env.CI ? {} : { channel: "chrome" };

// Runs against the local stack. If nothing is listening, Playwright starts the API and the web app itself.
export default defineConfig({
  testDir: ".",
  timeout: 60_000,
  expect: { timeout: 15_000 },
  fullyParallel: true,
  workers: 3,
  retries: process.env.CI ? 1 : 0,
  reporter: [["list"]],
  outputDir: "../../test-results",
  use: { baseURL, trace: "retain-on-failure", ...browser },
  projects: [
    { name: "desktop", use: { ...devices["Desktop Chrome"], ...browser }, testIgnore: /mobile\.spec\.ts/ },
    { name: "mobile", use: { ...devices["Pixel 7"], ...browser }, testMatch: /mobile\.spec\.ts/ },
  ],
  webServer: [
    { command: "uv run atlas serve", url: "http://127.0.0.1:8000/api/health", reuseExistingServer: true, cwd: "../..", timeout: 120_000 },
    { command: "pnpm dev:web", url: baseURL, reuseExistingServer: true, cwd: "../..", timeout: 180_000 },
  ],
});
