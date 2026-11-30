import { test, expect } from '@playwright/test';

test('inspect explicitly synthetic data, switch market, compare and export', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByText('Synthetic demonstration data.')).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Market snapshot' })).toBeVisible();
  await page.getByLabel('Research market').selectOption('county:06065');
  await expect(page.locator('.metric').filter({ hasText: 'Households' }).locator('strong')).toHaveText('0');
  await expect(page.locator('.metric').filter({ hasText: 'Housing units' }).locator('strong')).toHaveText('Unavailable');
  await expect(page.getByRole('table', { name: 'County survey estimate comparison' })).toContainText('Example Coast County');
  await expect(page.getByRole('table', { name: 'County survey estimate comparison' })).toContainText('Example Valley County');
  await expect(page.getByRole('heading', { name: 'Job activity' })).toBeVisible();
  await expect(page.getByRole('table', { name: 'Recent local verification jobs' })).toContainText('succeeded');
  const download = page.waitForEvent('download');
  await page.getByRole('link', { name: 'Export CSV' }).click();
  expect((await download).suggestedFilename()).toBe('market.csv');
  await expect(page.getByText('Unverified — excluded from historical as-of analysis.')).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  await expect(page.getByLabel('Research market')).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
});
