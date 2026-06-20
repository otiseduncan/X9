import { expect, test } from '@playwright/test';

test('app loads and typed chat pipeline renders deterministic answer', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByRole('heading', { name: 'XV9' })).toBeVisible();
  await expect(page.getByLabel('XV9 avatar idle')).toBeVisible();
  await page.getByPlaceholder('Ask XV9...').fill("what's your name");
  await page.getByLabel('Send').click();
  await expect(page.getByText('identity')).toBeVisible();
});
