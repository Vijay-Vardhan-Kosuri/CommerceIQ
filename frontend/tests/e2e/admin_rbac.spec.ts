import { expect, test } from "@playwright/test";

test("viewer does not see user management link", async ({ page }) => {
  await page.goto("/login");
  await page.fill("#email", "viewer@ecom.local");
  await page.fill("#password", "DemoPass123!");
  await page.click('button[type="submit"]');
  await expect(page.getByText("Executive Analytics Dashboard")).toBeVisible();
  await expect(page.locator('a:has-text("User Management")')).toHaveCount(0);
});
