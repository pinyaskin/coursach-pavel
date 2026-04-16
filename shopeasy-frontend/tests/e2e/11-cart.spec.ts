import { test, expect } from '@playwright/test';

test('cart page shows empty state', async ({ page }) => {
  await page.goto('/cart');
  
  await expect(page.locator('[data-testid="cart-page"]')).toBeVisible();
  await expect(page.locator('text=Ваша корзина пуста')).toBeVisible();
  await expect(page.locator('[data-testid="go-to-catalog"]')).toBeVisible();
});

test('add item to cart and view', async ({ page }) => {
  await page.goto('/catalog/product/1');
  await page.click('[data-testid="add-to-cart"]');
  await expect(page.locator('text=Добавлено в корзину')).toBeVisible();
  
  await page.goto('/cart');
  await expect(page.locator('[data-testid="cart-item-1-name"]')).toBeVisible();
  await expect(page.locator('[data-testid="cart-total"]')).toBeVisible();
});

test('increase item quantity', async ({ page }) => {
  await page.goto('/catalog/product/1');
  await page.click('[data-testid="add-to-cart"]');
  await page.goto('/cart');
  
  const initialQty = await page.locator('[data-testid="quantity-1"]').textContent();
  await page.click('[data-testid="increase-1"]');
  const newQty = await page.locator('[data-testid="quantity-1"]').textContent();
  
  expect(parseInt(newQty || '0')).toBeGreaterThan(parseInt(initialQty || '0'));
});

test('decrease item quantity', async ({ page }) => {
  await page.goto('/catalog/product/1');
  await page.click('[data-testid="add-to-cart"]');
  await page.goto('/cart');
  
  await page.click('[data-testid="increase-1"]');
  await page.click('[data-testid="decrease-1"]');
  const qty = await page.locator('[data-testid="quantity-1"]').textContent();
  
  expect(qty).toBe('1');
});

test('remove item from cart', async ({ page }) => {
  await page.goto('/catalog/product/1');
  await page.click('[data-testid="add-to-cart"]');
  await page.goto('/cart');
  
  await page.click('[data-testid="remove-1"]');
  await expect(page.locator('text=Товар удалён из корзины')).toBeVisible();
  await expect(page.locator('text=Ваша корзина пуста')).toBeVisible();
});

test('checkout button navigates', async ({ page }) => {
  await page.goto('/catalog/product/1');
  await page.click('[data-testid="add-to-cart"]');
  await page.goto('/cart');
  
  await page.click('[data-testid="checkout-button"]');
  await expect(page).toHaveURL('/checkout');
});

test('continue shopping navigates to catalog', async ({ page }) => {
  // First add an item to cart so we can see the full cart page
  await page.goto('/catalog/product/1');
  await page.click('[data-testid="add-to-cart"]');
  await page.goto('/cart');
  
  // Wait for cart to load
  await expect(page.locator('[data-testid="cart-item-1-name"]')).toBeVisible({ timeout: 5000 });
  await page.locator('[data-testid="continue-shopping"]').click();
  await expect(page).toHaveURL('/catalog');
});
