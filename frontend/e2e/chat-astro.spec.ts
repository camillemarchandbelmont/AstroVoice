/**
 * E2E tests for AstroVoice Phase 0.3 — Astro tool calling in the chat UI.
 *
 * Prerequisites:
 *   - Backend running on http://127.0.0.1:8000 with astro tools registered
 *   - Frontend running on http://127.0.0.1:3000
 *   - Valid AWS credentials for Bedrock
 *
 * Run: cd frontend && npx playwright test
 */

import { test, expect } from "@playwright/test";

test.describe("Chat UI — basic rendering", () => {
  test("loads the welcome screen with ASTRA header", async ({ page }) => {
    await page.goto("/");
    await expect(
      page.getByRole("heading", { name: "✨ ASTRA", level: 1 })
    ).toBeVisible();
    await expect(page.getByText("Bienvenue chez ASTRA")).toBeVisible();
    await expect(
      page.getByPlaceholder("Posez votre question")
    ).toBeVisible();
  });

  test("send button is disabled when input is empty", async ({ page }) => {
    await page.goto("/");
    await expect(page.getByRole("button", { name: "Envoyer" })).toBeDisabled();
  });

  test("send button enables when text is typed", async ({ page }) => {
    await page.goto("/");
    await page.getByPlaceholder("Posez votre question").fill("Bonjour");
    await expect(page.getByRole("button", { name: "Envoyer" })).toBeEnabled();
  });
});

test.describe("Chat UI — message flow", () => {
  test("user message appears in chat after sending", async ({ page }) => {
    await page.goto("/");
    const input = page.getByPlaceholder("Posez votre question");
    await input.fill("Bonjour ASTRA");
    await page.getByRole("button", { name: "Envoyer" }).click();

    // User message should appear
    await expect(page.getByText("Bonjour ASTRA")).toBeVisible();
  });

  test("assistant responds with non-empty text", async ({ page }) => {
    await page.goto("/");
    const input = page.getByPlaceholder("Posez votre question");
    await input.fill("Dis-moi bonjour");
    await page.getByRole("button", { name: "Envoyer" }).click();

    // Wait for assistant response — look for any content in prose container
    await expect(
      page.locator(".prose").first()
    ).toContainText(/.+/, { timeout: 60_000 });
  });

  test("no duplicate assistant messages on simple response", async ({
    page,
  }) => {
    await page.goto("/");
    const input = page.getByPlaceholder("Posez votre question");
    await input.fill("Dis juste: OK");
    await page.getByRole("button", { name: "Envoyer" }).click();

    // Wait for response to complete (status back to "Prêt")
    await expect(page.getByText("Prêt")).toBeVisible({ timeout: 60_000 });

    // Count assistant message bubbles (prose containers)
    const assistantBubbles = page.locator(".prose");
    const count = await assistantBubbles.count();
    expect(count).toBe(1); // Exactly one assistant message
  });
});

test.describe("Tool calling — natal chart", () => {
  test("natal chart request triggers tool call and produces structured response", async ({
    page,
  }) => {
    await page.goto("/");
    const input = page.getByPlaceholder("Posez votre question");
    await input.fill(
      "Calcule mon thème natal, je suis né le 15/03/1990 à 14h30 à Paris"
    );
    await page.getByRole("button", { name: "Envoyer" }).click();

    // Should show "ASTRA répond..." or tool calling status
    await expect(
      page.getByText(/ASTRA répond|Outil en cours|tool_calling/i)
    ).toBeVisible({ timeout: 30_000 });

    // Wait for response to contain natal chart data (may be in 2nd prose block after tool call)
    await expect(
      page.locator(".prose").last()
    ).toContainText(/Poissons|Soleil|thème natal/i, { timeout: 120_000 });

    // Status should return to "Prêt" — tool calls can take up to 60s
    await expect(page.getByText("Prêt")).toBeVisible({ timeout: 120_000 });
  });

  test("no duplicate messages after tool call", async ({ page }) => {
    await page.goto("/");
    const input = page.getByPlaceholder("Posez votre question");
    await input.fill("Mon thème natal: 01/07/2000 Lyon 12:00");
    await page.getByRole("button", { name: "Envoyer" }).click();

    // Wait for completion
    await expect(page.getByText("Prêt")).toBeVisible({ timeout: 120_000 });

    // Count assistant message bubbles — tool calls may produce 2 segments
    // (pre-tool text + post-tool interpretation) but NOT duplicates
    const assistantBubbles = page.locator(".prose");
    const count = await assistantBubbles.count();

    // Each bubble should have unique content (no exact duplicates)
    const contents: string[] = [];
    for (let i = 0; i < count; i++) {
      const text = await assistantBubbles.nth(i).textContent();
      contents.push(text || "");
    }
    const uniqueContents = new Set(contents);
    expect(uniqueContents.size).toBe(contents.length); // No duplicates
  });

  test("no React key warnings in console", async ({ page }) => {
    const consoleErrors: string[] = [];
    page.on("console", (msg) => {
      if (
        msg.type() === "error" &&
        msg.text().includes("same key")
      ) {
        consoleErrors.push(msg.text());
      }
    });

    await page.goto("/");
    const input = page.getByPlaceholder("Posez votre question");
    await input.fill(
      "Calcule mon thème natal, né le 25/12/1995 à 08:00 à Toulouse"
    );
    await page.getByRole("button", { name: "Envoyer" }).click();

    // Wait for completion
    await expect(page.getByText("Prêt")).toBeVisible({ timeout: 120_000 });

    // No "same key" React errors should have been logged
    expect(consoleErrors).toHaveLength(0);
  });
});

test.describe("Tool calling — horoscope", () => {
  test("horoscope request produces sign-specific content", async ({
    page,
  }) => {
    await page.goto("/");
    const input = page.getByPlaceholder("Posez votre question");
    await input.fill("Donne-moi l'horoscope du jour pour le Bélier");
    await page.getByRole("button", { name: "Envoyer" }).click();

    // Response should mention Bélier (may be in 2nd prose block after tool call)
    await expect(
      page.locator(".prose").last()
    ).toContainText(/Bélier|♈/i, { timeout: 120_000 });
  });
});

test.describe("Markdown rendering", () => {
  test("tables render as HTML table elements, not raw pipes", async ({
    page,
  }) => {
    await page.goto("/");
    const input = page.getByPlaceholder("Posez votre question");
    await input.fill(
      "Calcule mon thème natal, né le 15/03/1990 à 14h30 à Paris"
    );
    await page.getByRole("button", { name: "Envoyer" }).click();

    // Wait for response
    await expect(page.getByText("Prêt")).toBeVisible({ timeout: 120_000 });

    // Check that there are actual HTML <table> elements rendered
    const tables = page.locator(".prose table");
    const tableCount = await tables.count();

    // The response should have at least one table
    // (natal chart has planet positions table)
    expect(tableCount).toBeGreaterThanOrEqual(1);

    // Verify no raw pipe characters in table area
    // (raw markdown tables show "| Planète | Signe |")
    const firstBubble = page.locator(".prose").first();
    const rawContent = await firstBubble.textContent();

    // There should NOT be raw markdown table syntax like "|---|"
    expect(rawContent).not.toContain("|---|");
  });
});

test.describe("Session management", () => {
  test("nouvelle session clears messages", async ({ page }) => {
    await page.goto("/");
    const input = page.getByPlaceholder("Posez votre question");
    await input.fill("Bonjour");
    await page.getByRole("button", { name: "Envoyer" }).click();

    // Wait for response
    await expect(page.locator(".prose").first()).toContainText(/.+/, {
      timeout: 60_000,
    });

    // Click "Nouvelle session" — first click shows confirmation
    await page.getByRole("button", { name: "Nouvelle session" }).click();
    // Second click confirms
    await page.getByRole("button", { name: "Confirmer ?" }).click();

    // Welcome screen should reappear
    await expect(page.getByText("Bienvenue chez ASTRA")).toBeVisible();

    // No messages should remain
    const bubbles = page.locator(".prose");
    await expect(bubbles).toHaveCount(0);
  });
});
