import { test, expect } from '@playwright/test';

test('check console errors', async ({ page }) => {
  const errors: string[] = [];
  
  page.on('console', msg => {
    if (msg.type() === 'error') {
      errors.push(msg.text());
    }
  });
  
  page.on('pageerror', error => {
    errors.push(error.message);
  });
  
  await page.goto('/');
  
  // Wait a bit for any errors to appear
  await page.waitForTimeout(3000);
  
  console.log('Console errors:', errors);
  
  // Check page title
  await expect(page).toHaveTitle(/ShopEasy/);
  
  // Check if root div exists
  await expect(page.locator('#root')).toBeVisible();
  
  // Report errors
  if (errors.length > 0) {
    console.error('JavaScript errors found:', errors);
  }
});
