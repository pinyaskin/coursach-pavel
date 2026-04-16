import { test, expect } from '@playwright/test';

test('catalog page loads', async ({ page }) => {
  await page.goto('/catalog');
  
  await expect(page.locator('text=Каталог товаров')).toBeVisible();
  await expect(page.locator('[data-testid="filters-panel"]')).toBeVisible();
  await expect(page.locator('[data-testid="products-grid"]')).toBeVisible();
});

test('search products', async ({ page }) => {
  await page.goto('/catalog');
  
  await page.getByLabel('Поиск').fill('Смартфон');
  await page.click('[data-testid="apply-filters"]');
  
  await expect(page.locator('text=Найдено товаров: 1')).toBeVisible();
});

test('filter by category', async ({ page }) => {
  await page.goto('/catalog');
  
  await page.getByLabel('Категория').click();
  await page.locator('[role="option"]:has-text("Одежда")').click();
  await page.click('[data-testid="apply-filters"]');
  
  await expect(page.locator('text=Найдено товаров: 2')).toBeVisible();
});

test('sort by price ascending', async ({ page }) => {
  await page.goto('/catalog');
  
  await page.getByLabel('Сортировка').click();
  await page.locator('[role="option"]:has-text("Сначала дешевле")').click();
  await page.click('[data-testid="apply-filters"]');
  
  await expect(page.locator('[data-testid="product-8"]')).toBeVisible();
});

test('reset filters', async ({ page }) => {
  await page.goto('/catalog');
  
  await page.getByLabel('Поиск').fill('Смартфон');
  await page.click('[data-testid="apply-filters"]');
  await expect(page.locator('text=Найдено товаров: 1')).toBeVisible();
  
  await page.click('button:has-text("Сбросить")');
  await expect(page.locator('text=Найдено товаров: 8')).toBeVisible();
});
