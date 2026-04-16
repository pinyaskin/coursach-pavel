import { test, expect } from '@playwright/test';

test('product page loads', async ({ page }) => {
  await page.goto('/catalog/product/1');
  
  await expect(page.locator('[data-testid="product-page"]')).toBeVisible();
  await expect(page.locator('[data-testid="product-name"]')).toBeVisible();
  await expect(page.locator('[data-testid="product-price"]')).toBeVisible();
  await expect(page.locator('[data-testid="product-image"]')).toBeVisible();
});

test('add to cart', async ({ page }) => {
  await page.goto('/catalog/product/1');
  
  await page.click('[data-testid="add-to-cart"]');
  
  await expect(page.locator('text=Добавлено в корзину')).toBeVisible();
});

test('change quantity', async ({ page }) => {
  await page.goto('/catalog/product/1');
  
  await page.locator('[data-testid="quantity-input"] input').fill('5');
  await page.click('[data-testid="add-to-cart"]');
  
  await expect(page.locator('text=Добавлено в корзину: Смартфон X x5')).toBeVisible();
});

test('toggle favorite', async ({ page }) => {
  await page.goto('/catalog/product/1');
  
  await page.click('[data-testid="toggle-favorite"]');
  await expect(page.locator('text=Добавлено в избранное')).toBeVisible();
  
  await page.click('[data-testid="toggle-favorite"]');
  await expect(page.locator('text=Удалено из избранного')).toBeVisible();
});

test('switch tabs', async ({ page }) => {
  await page.goto('/catalog/product/1');
  
  await page.click('[data-testid="tab-reviews"]');
  await expect(page.locator('text=Отзывы')).toBeVisible();
  
  await page.click('[data-testid="tab-description"]');
  await expect(page.locator('text=Описание')).toBeVisible();
});

test('back button works', async ({ page }) => {
  await page.goto('/catalog');
  await page.click('[data-testid="product-1"]');
  await page.waitForURL('/catalog/product/1');
  
  await page.click('button:has-text("Назад")');
  await expect(page).toHaveURL('/catalog');
});
