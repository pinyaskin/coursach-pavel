import { test, expect } from '@playwright/test';

test('logout button visible when authenticated', async ({ page }) => {
  // Simulate authenticated state by setting localStorage
  await page.goto('/');
  await page.evaluate(() => {
    localStorage.setItem('access_token', 'test-token');
    localStorage.setItem('user_role', 'customer');
    localStorage.setItem('user_type', 'customer');
  });
  await page.reload();
  
  // Wait for header to appear
  await page.waitForSelector('[data-testid="header"]', { timeout: 10000 });
  
  // Check logout button is visible
  await expect(page.locator('[data-testid="header-logout"]')).toBeVisible();
  await expect(page.locator('[data-testid="header-profile"]')).toBeVisible();
  await expect(page.locator('[data-testid="header-login"]')).not.toBeVisible();
});

test('logout clears state and redirects', async ({ page }) => {
  // Simulate authenticated state
  await page.goto('/');
  await page.evaluate(() => {
    localStorage.setItem('access_token', 'test-token');
    localStorage.setItem('user_role', 'customer');
    localStorage.setItem('user_type', 'customer');
  });
  await page.reload();
  await page.waitForSelector('[data-testid="header"]', { timeout: 10000 });
  
  // Click logout
  await page.click('[data-testid="header-logout"]');
  
  // Should redirect to home and show login button
  await expect(page).toHaveURL('/');
  await expect(page.locator('[data-testid="header-login"]')).toBeVisible();
  await expect(page.locator('[data-testid="header-logout"]')).not.toBeVisible();
});
