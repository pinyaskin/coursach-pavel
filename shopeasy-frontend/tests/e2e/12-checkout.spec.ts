import { test, expect } from '@playwright/test';

test('checkout page shows empty state', async ({ page }) => {
  await page.goto('/checkout');
  
  await expect(page.locator('[data-testid="checkout-page"]')).toBeVisible();
  await expect(page.locator('text=Ваша корзина пуста')).toBeVisible();
});

test('checkout form fields', async ({ page }) => {
  await page.goto('/catalog/product/1');
  await page.click('[data-testid="add-to-cart"]');
  await page.goto('/checkout');
  
  await expect(page.locator('[data-testid="input-name"]')).toBeVisible();
  await expect(page.locator('[data-testid="input-email"]')).toBeVisible();
  await expect(page.locator('[data-testid="input-phone"]')).toBeVisible();
  await expect(page.locator('[data-testid="input-city"]')).toBeVisible();
  await expect(page.locator('[data-testid="input-address"]')).toBeVisible();
  await expect(page.locator('[data-testid="select-delivery"]')).toBeVisible();
  await expect(page.locator('[data-testid="select-payment"]')).toBeVisible();
});

test('checkout success', async ({ page }) => {
  await page.goto('/catalog/product/1');
  await page.click('[data-testid="add-to-cart"]');
  await page.goto('/checkout');
  
  await page.locator('[data-testid="input-name"] input').fill('Иван Петров');
  await page.locator('[data-testid="input-email"] input').fill('ivan@example.com');
  await page.locator('[data-testid="input-phone"] input').fill('+79991234567');
  await page.locator('[data-testid="input-city"] input').fill('Москва');
  await page.locator('[data-testid="input-address"] textarea').first().fill('ул. Пушкина, д. 10');
  await page.locator('[data-testid="submit-order"]').click();
  
  await expect(page.locator('text=Заказ успешно оформлен!')).toBeVisible();
});

test('checkout total displayed', async ({ page }) => {
  await page.goto('/catalog/product/1');
  await page.click('[data-testid="add-to-cart"]');
  await page.goto('/checkout');
  
  await expect(page.locator('[data-testid="checkout-total"]')).toBeVisible();
});

test('back to cart from checkout', async ({ page }) => {
  await page.goto('/catalog/product/1');
  await page.click('[data-testid="add-to-cart"]');
  await page.goto('/checkout');
  
  await page.click('button:has-text("Назад в корзину")');
  await expect(page).toHaveURL('/cart');
});
