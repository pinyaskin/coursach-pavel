import { test, expect } from '@playwright/test';

test('product page loads', async ({ page }) => {
  await page.goto('/catalog/product/1');

  await expect(page.locator('[data-testid="product-page"]')).toBeVisible();
  await expect(page.locator('[data-testid="product-name"]')).toBeVisible();
  await expect(page.locator('[data-testid="product-price"]')).toBeVisible();
});

test('add to cart from product page', async ({ page }) => {
  await page.goto('/catalog/product/1');

  await page.getByTestId('add-to-cart').click();

  // Check notification
  await expect(page.locator('[data-testid="notistack-snackbar"]')).toBeVisible();
});

test('toggle favorite', async ({ page }) => {
  await page.goto('/catalog/product/1');

  // Click favorite button
  await page.getByTestId('toggle-favorite').click();

  // Should redirect to login if not authenticated
  await page.waitForTimeout(500);
  expect(page.url()).toContain('/auth/login');
});

test('quantity input exists', async ({ page }) => {
  await page.goto('/catalog/product/1');

  await expect(page.getByTestId('quantity-input')).toBeVisible();
});

test('tabs exist', async ({ page }) => {
  await page.goto('/catalog/product/1');

  await expect(page.getByTestId('tab-description')).toBeVisible();
  await expect(page.getByTestId('tab-reviews')).toBeVisible();
});

test('back button works', async ({ page }) => {
  await page.goto('/catalog');
  await page.goto('/catalog/product/1');

  await page.getByRole('button', { name: '← Назад' }).click();

  expect(page.url()).toContain('/catalog');
});
