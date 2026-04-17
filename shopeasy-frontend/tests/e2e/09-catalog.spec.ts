import { test, expect } from '@playwright/test';

test('catalog page loads with API data', async ({ page }) => {
  await page.goto('/catalog');

  await expect(page.locator('[data-testid="catalog-page"]')).toBeVisible();
  await expect(page.locator('[data-testid="filters-panel"]')).toBeVisible();
  await expect(page.locator('[data-testid="products-grid"]')).toBeVisible();
});

test('search products via API', async ({ page }) => {
  await page.goto('/catalog');

  await page.getByTestId('search-input').fill('Смартфон');
  await page.getByTestId('search-input-field').fill('Смартфон');
  await page.getByTestId('apply-filters').click();

  // Wait for results
  await page.waitForTimeout(1000);
  
  // Should find at least 1 product
  const products = page.locator('[data-testid^="product-"]');
  await expect(products.first()).toBeVisible();
});

test('filter by category via API', async ({ page }) => {
  await page.goto('/catalog');

  // Wait for categories to load
  await page.waitForTimeout(500);
  
  await page.getByTestId('category-select').click();
  await page.locator('[role="option"]:has-text("Электроника")').first().click();
  await page.getByTestId('apply-filters').click();

  // Wait for results
  await page.waitForTimeout(1000);
  
  const products = page.locator('[data-testid^="product-"]');
  await expect(products.first()).toBeVisible();
});

test('sort by price ascending', async ({ page }) => {
  await page.goto('/catalog');

  await page.getByTestId('sort-select').click();
  await page.locator('[role="option"]:has-text("Сначала дешевле")').click();
  await page.getByTestId('apply-filters').click();

  // Wait for results
  await page.waitForTimeout(1000);
  
  const products = page.locator('[data-testid^="product-"]');
  await expect(products.first()).toBeVisible();
});

test('reset filters', async ({ page }) => {
  await page.goto('/catalog');

  await page.getByTestId('search-input').fill('Смартфон');
  await page.getByTestId('search-input-field').fill('Смартфон');
  await page.getByTestId('apply-filters').click();

  // Wait for results
  await page.waitForTimeout(1000);
  
  // Reset
  await page.getByRole('button', { name: 'Сбросить' }).click();
  
  // Wait for reset
  await page.waitForTimeout(500);
  
  // Search should be cleared
  await expect(page.getByTestId('search-input')).toHaveValue('');
});
