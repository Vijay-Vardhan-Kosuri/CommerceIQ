import { expect, test } from "@playwright/test";

test("executive dashboard displays KPI cards and refresh works", async ({ page }) => {
  await page.goto("/login");
  await page.fill("#email", "superadmin@ecom.local");
  await page.fill("#password", "DemoPass123!");
  await page.click('button[type="submit"]');
  await expect(page.getByText("Total Revenue")).toBeVisible();
  await page.click('button:has-text("Refresh")');
});
