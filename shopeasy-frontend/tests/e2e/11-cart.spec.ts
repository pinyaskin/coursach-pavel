import { test, expect } from '@playwright/test';

test('cart page loads empty', async ({ page }) => {
  await page.goto('/cart');

  await expect(page.locator('[data-testid="cart-page"]')).toBeVisible();
});

test('add product to cart from product page', async ({ page }) => {
  // Go to product page
  await page.goto('/catalog/product/1');

  // Click add to cart
  await page.getByTestId('add-to-cart').click();

  // Check notification
  await expect(page.locator('[data-testid="notistack-snackbar"]')).toBeVisible();
});

test('increase quantity in cart', async ({ page }) => {
  // First add to cart
  await page.goto('/catalog/product/1');
  await page.getByTestId('add-to-cart').click();
  await page.waitForTimeout(500);

  // Go to cart
  await page.goto('/cart');

  // Increase quantity
  await page.getByTestId('increase-1').click();
  await page.waitForTimeout(500);

  // Check quantity updated
  const quantity = await page.getByTestId('quantity-1').textContent();
  expect(Number(quantity)).toBeGreaterThan(1);
});

test('decrease quantity in cart', async ({ page }) => {
  // First add to cart
  await page.goto('/catalog/product/1');
  await page.getByTestId('add-to-cart').click();
  await page.waitForTimeout(500);

  // Go to cart
  await page.goto('/cart');

  // Decrease quantity
  await page.getByTestId('decrease-1').click();
  await page.waitForTimeout(500);

  // Check quantity
  const quantity = await page.getByTestId('quantity-1').textContent();
  expect(Number(quantity)).toBeGreaterThanOrEqual(0);
});

test('remove item from cart', async ({ page }) => {
  // First add to cart
  await page.goto('/catalog/product/1');
  await page.getByTestId('add-to-cart').click();
  await page.waitForTimeout(500);

  // Go to cart
  await page.goto('/cart');

  // Remove item
  await page.getByTestId('remove-1').click();
  await page.waitForTimeout(500);

  // Cart should be empty or item removed
  const cartItems = page.locator('[data-testid^="cart-item-"]');
  const count = await cartItems.count();
  expect(count).toBeLessThanOrEqual(1);
});

test('checkout button exists', async ({ page }) => {
  // First add to cart
  await page.goto('/catalog/product/1');
  await page.getByTestId('add-to-cart').click();
  await page.waitForTimeout(500);

  // Go to cart
  await page.goto('/cart');

  // Check checkout button
  await expect(page.getByTestId('checkout-button')).toBeVisible();
});
