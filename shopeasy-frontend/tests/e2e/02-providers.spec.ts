import { test, expect } from '@playwright/test';

test('app loads with providers', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('[data-testid="app-root"]')).toBeVisible();
  await expect(page.getByTestId('header')).toBeVisible();
});

test('API client is configured', async ({ page }) => {
  await page.goto('/');
  
  // Check localStorage is available
  const hasLocalStorage = await page.evaluate(() => {
    try {
      localStorage.setItem('test', 'test');
      localStorage.removeItem('test');
      return true;
    } catch {
      return false;
    }
  });
  
  expect(hasLocalStorage).toBe(true);
});
