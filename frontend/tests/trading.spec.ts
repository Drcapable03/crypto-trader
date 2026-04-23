import { test, expect } from "@playwright/test";

test.describe("Cryptex Trading Platform", () => {
  test("homepage loads and shows login/register links", async ({ page }) => {
    await page.goto("/");
    await expect(page).toHaveTitle(/Cryptex/);
    await expect(page.getByText("Get Started")).toBeVisible();
    await expect(page.getByText("Sign In")).toBeVisible();
  });

  test("user can login with demo credentials", async ({ page }) => {
    await page.goto("/login");

    // Fill in demo credentials
    await page.getByPlaceholder("you@example.com").fill("alice@demo.com");
    await page.getByPlaceholder("Enter your password").fill("demo123");
    await page.getByRole("button", { name: "Sign In" }).click();

    // Should redirect to dashboard
    await expect(page).toHaveURL(/.*dashboard/);
    await expect(page.getByText("Dashboard").first()).toBeVisible();
    await expect(page.getByText(/USDT Balance/)).toBeVisible();
  });

  test("user can navigate to trading page and see assets", async ({ page }) => {
    // Login first
    await page.goto("/login");
    await page.getByPlaceholder("you@example.com").fill("alice@demo.com");
    await page.getByPlaceholder("Enter your password").fill("demo123");
    await page.getByRole("button", { name: "Sign In" }).click();
    await page.waitForURL(/.*dashboard/);

    // Navigate to trading
    await page.getByText("Trading").click();
    await expect(page).toHaveURL(/.*trading/);

    // Check trading elements
    await expect(page.getByText("Select Asset")).toBeVisible();
    await expect(page.getByText("BTC").first()).toBeVisible();
    await expect(page.getByText("ETH").first()).toBeVisible();

    // Check timeframes
    await expect(page.getByText("1M")).toBeVisible();
    await expect(page.getByText("5M")).toBeVisible();
    await expect(page.getByText("UP")).toBeVisible();
    await expect(page.getByText("DOWN")).toBeVisible();
  });
});
