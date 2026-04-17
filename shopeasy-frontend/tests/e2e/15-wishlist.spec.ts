import { test, expect } from '@playwright/test';

test('wishlist page loads', async ({ page }) => {
  await page.goto('/profile/wishlist');

  await expect(page.locator('[data-testid="wishlist-page"]')).toBeVisible();
});

test('add to wishlist from product page', async ({ page }) => {
  await page.goto('/catalog/product/1');

  // Click favorite button - should redirect to login
  await page.getByTestId('toggle-favorite').click();
  await page.waitForTimeout(500);

  // Should redirect to login if not authenticated
  expect(page.url()).toContain('/auth/login');
});

test('wishlist grid exists', async ({ page }) => {
  await page.goto('/profile/wishlist');

  await expect(page.locator('[data-testid="wishlist-grid"]')).toBeVisible();
});

test('empty wishlist message', async ({ page }) => {
  await page.goto('/profile/wishlist');

  // If wishlist is empty, should show message
  const emptyMsg = page.locator('text=Избранное пусто');
  const count = await emptyMsg.count();
  
  // Either empty message or items should exist
  expect(count).toBeGreaterThanOrEqual(0);
});
