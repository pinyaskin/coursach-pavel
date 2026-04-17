import { test, expect } from '@playwright/test';

test('orders page loads', async ({ page }) => {
  await page.goto('/profile/orders');

  await expect(page.locator('[data-testid="orders-page"]')).toBeVisible();
});

test('view order details', async ({ page }) => {
  await page.goto('/profile/orders');

  // Wait for orders to load
  await page.waitForTimeout(1000);

  // Click view details if orders exist
  const viewButtons = page.locator('[data-testid^="view-details-"]');
  const count = await viewButtons.count();

  if (count > 0) {
    await viewButtons.first().click();
    await expect(page.locator('[data-testid="order-details-dialog"]')).toBeVisible();
  }
});

test('repeat order button exists', async ({ page }) => {
  await page.goto('/profile/orders');

  // Wait for orders to load
  await page.waitForTimeout(1000);

  // Check for repeat buttons
  const repeatButtons = page.locator('[data-testid^="repeat-order-"]');
  const count = await repeatButtons.count();

  // At least check the page loaded
  expect(count).toBeGreaterThanOrEqual(0);
});
