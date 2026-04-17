import { test, expect } from '@playwright/test';

test('profile page loads', async ({ page }) => {
  await page.goto('/profile');

  await expect(page.locator('[data-testid="profile-page"]')).toBeVisible();
});

test('edit profile button exists', async ({ page }) => {
  await page.goto('/profile');

  await expect(page.getByTestId('edit-button')).toBeVisible();
});

test('profile tabs exist', async ({ page }) => {
  await page.goto('/profile');

  await expect(page.getByTestId('tab-profile')).toBeVisible();
  await expect(page.getByTestId('tab-security')).toBeVisible();
});

test('profile avatar exists', async ({ page }) => {
  await page.goto('/profile');

  await expect(page.getByTestId('profile-avatar')).toBeVisible();
});

test('profile name and email exist', async ({ page }) => {
  await page.goto('/profile');

  await expect(page.getByTestId('profile-name')).toBeVisible();
  await expect(page.getByTestId('profile-email')).toBeVisible();
});
