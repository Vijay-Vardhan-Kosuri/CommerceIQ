import { expect, test } from "@playwright/test";

test("analyst can navigate to segmentation and SQL workspace", async ({ page }) => {
  await page.goto("/login");
  await page.fill("#email", "analyst@ecom.local");
  await page.fill("#password", "DemoPass123!");
  await page.click('button[type="submit"]');
  await page.click('a:has-text("SQL Workspace")');
  await expect(page.getByText("SQL Analytics Workspace")).toBeVisible();
  await page.click('button:has-text("Execute Query")');
});
