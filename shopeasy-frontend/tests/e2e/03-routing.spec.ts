import { test, expect } from '@playwright/test';

test('app loads successfully', async ({ page }) => {
  await page.goto('/');
  
  // Wait for header
  await page.waitForSelector('[data-testid="header"]', { timeout: 10000 });
  await expect(page.locator('[data-testid="header"]')).toBeVisible();
  
  // Check navigation - use specific selectors
  await expect(page.getByTestId('header-logo')).toBeVisible();
  await expect(page.getByTestId('header-catalog')).toBeVisible();
  await expect(page.getByTestId('header-login')).toBeVisible();
});

test('navigation to catalog works', async ({ page }) => {
  await page.goto('/');
  await page.waitForSelector('[data-testid="header"]', { timeout: 10000 });
  
  // Click catalog
  await page.click('[data-testid="header-catalog"]');
  await expect(page).toHaveURL('/catalog');
  await expect(page.locator('text=Каталог товаров')).toBeVisible();
});

test('navigation to login works', async ({ page }) => {
  await page.goto('/');
  await page.waitForSelector('[data-testid="header"]', { timeout: 10000 });
  
  // Click login
  await page.click('[data-testid="header-login"]');
  await expect(page).toHaveURL('/auth/login');
  await expect(page.locator('text=Вход')).toBeVisible();
});

test('protected route redirects to login', async ({ page }) => {
  await page.goto('/profile');
  
  // Should redirect to login
  await expect(page).toHaveURL(/\/auth\/login/);
  await expect(page.locator('text=Вход')).toBeVisible();
});
