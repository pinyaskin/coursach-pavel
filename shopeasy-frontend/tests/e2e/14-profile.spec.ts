import { test, expect } from '@playwright/test';

test('profile page requires auth', async ({ page }) => {
  await page.goto('/profile');
  await expect(page).toHaveURL(/auth\/login|unauthorized/);
});

test('profile page shows user info', async ({ page }) => {
  await page.goto('/auth/login');
  await page.getByLabel('Email').fill('test@example.com');
  await page.getByLabel('Пароль').fill('password123');
  await page.click('[data-testid="submit-button"]');
  await page.waitForTimeout(500);
  
  await page.goto('/profile');
  
  await expect(page.locator('[data-testid="profile-page"]')).toBeVisible();
  await expect(page.locator('[data-testid="profile-avatar"]')).toBeVisible();
  await expect(page.locator('[data-testid="profile-name"]')).toBeVisible();
  await expect(page.locator('[data-testid="profile-email"]')).toBeVisible();
});

test('profile edit mode', async ({ page }) => {
  await page.goto('/auth/login');
  await page.getByLabel('Email').fill('test@example.com');
  await page.getByLabel('Пароль').fill('password123');
  await page.click('[data-testid="submit-button"]');
  await page.waitForTimeout(500);
  
  await page.goto('/profile');
  
  await page.click('[data-testid="edit-button"]');
  await expect(page.locator('[data-testid="input-firstname"]')).not.toBeDisabled();
  await expect(page.locator('[data-testid="input-lastname"]')).not.toBeDisabled();
});

test('profile cancel edit', async ({ page }) => {
  await page.goto('/auth/login');
  await page.getByLabel('Email').fill('test@example.com');
  await page.getByLabel('Пароль').fill('password123');
  await page.click('[data-testid="submit-button"]');
  await page.waitForTimeout(500);
  
  await page.goto('/profile');
  await page.click('[data-testid="edit-button"]');
  await page.click('[data-testid="cancel-button"]');
  
  await expect(page.locator('[data-testid="input-firstname"]')).toBeDisabled();
});

test('profile tabs switch', async ({ page }) => {
  await page.goto('/auth/login');
  await page.getByLabel('Email').fill('test@example.com');
  await page.getByLabel('Пароль').fill('password123');
  await page.click('[data-testid="submit-button"]');
  await page.waitForTimeout(500);
  
  await page.goto('/profile');
  
  await page.click('[data-testid="tab-security"]');
  await expect(page.locator('text=Безопасность')).toBeVisible();
  await expect(page.locator('[data-testid="input-current-password"]')).toBeVisible();
  
  await page.click('[data-testid="tab-notifications"]');
  await expect(page.locator('text=Уведомления')).toBeVisible();
});

test('profile save changes', async ({ page }) => {
  await page.goto('/auth/login');
  await page.getByLabel('Email').fill('test@example.com');
  await page.getByLabel('Пароль').fill('password123');
  await page.click('[data-testid="submit-button"]');
  await page.waitForTimeout(500);
  
  await page.goto('/profile');
  await page.click('[data-testid="edit-button"]');
  await page.click('[data-testid="save-button"]');
  
  await expect(page.locator('text=Профиль успешно обновлён')).toBeVisible();
});
