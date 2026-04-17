import { test, expect } from '@playwright/test';

test('reviews tab exists on product page', async ({ page }) => {
  await page.goto('/catalog/product/1');

  await expect(page.getByTestId('tab-reviews')).toBeVisible();
});

test('write review button requires login', async ({ page }) => {
  await page.goto('/catalog/product/1');

  // Click on reviews tab
  await page.getByTestId('tab-reviews').click();
  await page.waitForTimeout(500);

  // Should show login button for non-authenticated users
  const loginButton = page.locator('text=Войти для отзыва');
  await expect(loginButton).toBeVisible();
});

test('reviews list exists', async ({ page }) => {
  await page.goto('/catalog/product/1');

  // Click on reviews tab
  await page.getByTestId('tab-reviews').click();
  await page.waitForTimeout(500);

  // Reviews section should exist
  await expect(page.locator('text=Отзывы покупателей')).toBeVisible();
});
