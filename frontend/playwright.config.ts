import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  timeout: 180_000, // 3min — Bedrock tool calls can be slow
  expect: {
    timeout: 60_000,
  },
  fullyParallel: false, // Sequential — we share one backend
  retries: 0,
  use: {
    baseURL: "http://127.0.0.1:3000",
    trace: "on-first-retry",
    screenshot: "only-on-failure",
  },
  projects: [
    {
      name: "chromium",
      use: { browserName: "chromium" },
    },
  ],
  webServer: {
    command: "npx vite --host 127.0.0.1 --port 3000",
    port: 3000,
    reuseExistingServer: true, // Don't restart if already running
    timeout: 30_000,
  },
});
