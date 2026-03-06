import { test, expect } from '@playwright/test';

test('App loads and shows header', async ({ page }) => {
  await page.goto('http://localhost:5173');
  await expect(page.locator('h1')).toHaveText('Category Intelligence Radar');
  await page.screenshot({ path: 'app_load.png' });
});
