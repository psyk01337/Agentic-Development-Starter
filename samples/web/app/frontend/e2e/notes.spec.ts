import AxeBuilder from "@axe-core/playwright";
import { expect, test as base, type Page } from "@playwright/test";

import { APP_WITHOUT_API } from "../playwright.config";

// Every test fails if the page logs an error or a request fails.
const test = base.extend<{ noHiddenErrors: void }>({
  noHiddenErrors: [
    async ({ page }, use) => {
      const problems: string[] = [];
      page.on("console", (message) => {
        if (message.type() === "error") problems.push(message.text());
      });
      page.on("pageerror", (error) => problems.push(String(error)));
      page.on("response", (response) => {
        if (response.status() >= 400) problems.push(`${response.status()} ${response.url()}`);
      });
      await use();
      expect(problems).toEqual([]);
    },
    { auto: true },
  ],
});

const field = (page: Page) => page.getByLabel("New note");
const saved = (page: Page, text: string) =>
  page.getByRole("listitem").filter({ hasText: text });
const unique = (text: string) => `${text} ${crypto.randomUUID()}`;

async function expectAccessible(page: Page) {
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
}

test("a saved note is still there after a reload", async ({ page }) => {
  const note = unique("<b>Buy milk</b>");
  await page.goto("/");
  await field(page).fill(note);
  await page.getByRole("button", { name: "Save" }).click();
  await expect(page.getByRole("status")).toHaveText("Note saved.");
  await expect(field(page)).toHaveValue("");
  await expect(saved(page, note)).toBeVisible();

  await page.reload();
  await expect(saved(page, note)).toBeVisible();
  await expectAccessible(page);
});

test("a note can be saved with the keyboard alone", async ({ page }) => {
  const note = unique("Typed");
  await page.goto("/");
  await expect(page.getByText("Loading notes")).toBeHidden();
  await page.keyboard.press("Tab");
  await expect(field(page)).toBeFocused();
  await page.keyboard.type(note);
  await page.keyboard.press("Enter");
  await expect(saved(page, note)).toBeVisible();
});

test("bad input is explained, kept, and not saved", async ({ page }) => {
  const tooLong = unique("x".repeat(500));
  await page.goto("/");
  await field(page).fill("   ");
  await page.getByRole("button", { name: "Save" }).click();
  await expect(page.getByRole("status")).toHaveText("Write something first.");

  await field(page).fill(tooLong);
  await page.getByRole("button", { name: "Save" }).click();
  await expect(page.getByRole("status")).toHaveText("Keep it to 500 characters or fewer.");
  await expect(field(page)).toHaveValue(tooLong);
  await expectAccessible(page);

  await page.reload();
  await expect(page.getByText("Loading notes")).toBeHidden();
  await expect(saved(page, tooLong)).toHaveCount(0);
});

test("the page says so when the API is down, and keeps the text", async ({ page }) => {
  await page.goto(APP_WITHOUT_API);
  await expect(page.getByText("Notes are not available right now.")).toBeVisible();
  await field(page).fill("Do not lose me");
  await page.getByRole("button", { name: "Save" }).click();
  await expect(page.getByRole("status")).toHaveText("Your note was not saved. Try again.");
  await expect(field(page)).toHaveValue("Do not lose me");
});

test("the page loads within its speed budget", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText("Loading notes")).toBeHidden();
  const vitals = await page.evaluate(
    () =>
      new Promise<{ lcp: number; cls: number }>((resolve) => {
        let lcp = 0;
        let cls = 0;
        new PerformanceObserver((list) => {
          for (const entry of list.getEntries()) lcp = entry.startTime;
        }).observe({ type: "largest-contentful-paint", buffered: true });
        new PerformanceObserver((list) => {
          for (const entry of list.getEntries()) cls += (entry as unknown as { value: number }).value;
        }).observe({ type: "layout-shift", buffered: true });
        setTimeout(() => resolve({ lcp, cls }), 500);
      }),
  );
  // Core Web Vitals "good" limits. A local run is a floor, not a real-world measurement.
  expect(vitals.lcp).toBeGreaterThan(0);
  expect(vitals.lcp).toBeLessThan(2500);
  expect(vitals.cls).toBeLessThan(0.1);
});
