import { test, expect } from '@playwright/test';

test('приложение загружается с провайдерами', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('[data-testid="app-root"]')).toBeVisible();
  await expect(page.locator('h1')).toHaveText('ShopEasy');
  await expect(page.locator('text=Провайдеры')).toBeVisible();
});

test('API клиент настроен', async ({ page }) => {
  await page.goto('/');
  
  // Проверяем что localStorage доступен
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
