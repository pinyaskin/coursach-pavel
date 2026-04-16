import { test, expect } from '@playwright/test';

test('приложение загружается', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('[data-testid="app-root"]')).toBeVisible();
  await expect(page.locator('h1')).toHaveText('ShopEasy');
  await expect(page.locator('p')).toHaveText('Приложение загружено успешно!');
});
