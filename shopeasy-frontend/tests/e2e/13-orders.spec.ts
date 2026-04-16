import { test, expect } from '@playwright/test';

test('orders page requires auth', async ({ page }) => {
  // Try to access orders page without auth - should redirect to login
  await page.goto('/profile/orders');
  
  // Should redirect to login or unauthorized page
  await expect(page).toHaveURL(/auth\/login|unauthorized/);
  await expect(page.locator('text=Вход')).toBeVisible();
});
