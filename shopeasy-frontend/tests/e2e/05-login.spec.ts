import { test, expect } from '@playwright/test';

test('login page loads', async ({ page }) => {
  await page.goto('/auth/login');
  
  await expect(page.locator('text=Вход')).toBeVisible();
  await expect(page.locator('label:text("Email")')).toBeVisible();
  await expect(page.locator('label:text("Пароль")')).toBeVisible();
  await expect(page.locator('[data-testid="submit-button"]')).toBeVisible();
});

test('login validation', async ({ page }) => {
  await page.goto('/auth/login');
  
  // Try to submit without filling fields
  await page.click('[data-testid="submit-button"]');
  
  // Check validation errors appear
  await expect(page.locator('text=Некорректный email')).toBeVisible();
  await expect(page.locator('text=Минимум 6 символов')).toBeVisible();
});

test('login with invalid credentials', async ({ page }) => {
  await page.goto('/auth/login');
  
  await page.getByLabel('Email').fill('invalid@test.ru');
  await page.getByLabel('Пароль').fill('wrongpass');
  await page.click('[data-testid="submit-button"]');
  
  // Wait for error message
  await page.waitForTimeout(1000);
  await expect(page.locator('[data-testid="error-message"]')).toBeVisible();
});
