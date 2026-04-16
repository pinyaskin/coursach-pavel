import { test, expect } from '@playwright/test';

test('register page loads', async ({ page }) => {
  await page.goto('/auth/register');
  
  await expect(page.locator('text=Регистрация')).toBeVisible();
  await expect(page.getByLabel('Email')).toBeVisible();
  await expect(page.getByLabel('ФИО')).toBeVisible();
  await expect(page.getByLabel('Пароль')).toBeVisible();
  await expect(page.locator('[data-testid="submit-button"]')).toBeVisible();
});

test('register validation', async ({ page }) => {
  await page.goto('/auth/register');
  
  // Try to submit without filling fields
  await page.click('[data-testid="submit-button"]');
  
  // Check validation errors appear
  await expect(page.locator('text=Некорректный email')).toBeVisible();
  await expect(page.locator('text=Минимум 2 символа')).toBeVisible();
  await expect(page.locator('text=Минимум 6 символов')).toBeVisible();
});

test('register form fields', async ({ page }) => {
  await page.goto('/auth/register');
  
  // Fill all fields
  await page.getByLabel('Email').fill('test@example.com');
  await page.getByLabel('ФИО').fill('Иван Иванов');
  await page.getByLabel('Пароль').fill('password123');
  await page.getByLabel('Телефон').fill('+79990000000');
  
  // Verify values are filled
  await expect(page.getByLabel('Email')).toHaveValue('test@example.com');
  await expect(page.getByLabel('ФИО')).toHaveValue('Иван Иванов');
  await expect(page.getByLabel('Пароль')).toHaveValue('password123');
});

test('navigate to login from register', async ({ page }) => {
  await page.goto('/auth/register');
  
  await page.click('text=Уже есть аккаунт? Войти');
  await expect(page).toHaveURL('/auth/login');
  await expect(page.locator('text=Вход')).toBeVisible();
});
