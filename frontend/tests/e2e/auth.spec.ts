import { expect, test } from "@playwright/test";

test("login flow redirects to executive dashboard", async ({ page }) => {
  await page.goto("/login");
  await page.fill("#email", "superadmin@ecom.local");
  await page.fill("#password", "DemoPass123!");
  await page.click('button[type="submit"]');
  await expect(page.getByText("Executive Analytics Dashboard")).toBeVisible();
});
