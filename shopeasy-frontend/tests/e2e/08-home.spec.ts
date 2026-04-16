import { test, expect } from '@playwright/test';

test('home page loads with hero banner', async ({ page }) => {
  await page.goto('/');
  
  await expect(page.locator('[data-testid="hero-banner"]')).toBeVisible();
  await expect(page.locator('text=Добро пожаловать в ShopEasy')).toBeVisible();
  await expect(page.locator('[data-testid="shop-now-button"]')).toBeVisible();
});

test('home page shows categories', async ({ page }) => {
  await page.goto('/');
  
  await expect(page.locator('[data-testid="categories-grid"]')).toBeVisible();
  await expect(page.locator('[data-testid="category-1"]')).toBeVisible();
  await expect(page.locator('[data-testid="category-2"]')).toBeVisible();
});

test('home page shows popular products', async ({ page }) => {
  await page.goto('/');
  
  await expect(page.locator('[data-testid="products-grid"]')).toBeVisible();
  await expect(page.locator('[data-testid="product-1"]')).toBeVisible();
  await expect(page.locator('[data-testid="product-2"]')).toBeVisible();
});

test('shop now button navigates to catalog', async ({ page }) => {
  await page.goto('/');
  
  await page.click('[data-testid="shop-now-button"]');
  await expect(page).toHaveURL('/catalog');
});
