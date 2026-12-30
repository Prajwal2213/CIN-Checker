import { expect, test } from '@playwright/test';

test('checks the mixed example against the API', async ({ page }) => {
  test.skip(process.env.PLAYWRIGHT_API_SERVER !== '1' && process.env.PLAYWRIGHT_PHASE6 !== '1', 'Requires the built frontend and API server.');
  await page.goto('/');
  await expect(page.getByRole('heading', { name: 'CIN & LLPIN Checker' })).toBeVisible();
  await page.screenshot({ path: 'test-results/checker-desktop.png', fullPage: true });
  await page.getByRole('button', { name: 'Mixed list' }).click();
  await page.getByRole('button', { name: 'Validate identifiers' }).click();
  await expect(page.getByText('Showing 4 of 4 results')).toBeVisible();
  await expect(page.getByText('Format valid', { exact: true }).first()).toBeVisible();
  await page.getByRole('button', { name: 'Valid', exact: true }).click();
  await expect(page.getByText('Showing 3 of 4 results')).toBeVisible();
  await page.getByLabel('Search results').fill('Maharashtra');
  await expect(page.getByText('Showing 1 of 4 results')).toBeVisible();
  await page.getByLabel('Search results').fill('');
  await page.getByRole('button', { name: 'Invalid', exact: true }).click();
  await expect(page.getByText('Showing 1 of 4 results')).toBeVisible();
  await page.getByRole('button', { name: 'Details for line 3' }).click();
  await expect(page.getByRole('dialog')).toContainText('UNSUPPORTED_FORMAT');
  await page.keyboard.press('Escape');
  await expect(page.getByRole('dialog')).toHaveCount(0);
  await page.setViewportSize({ width: 360, height: 844 });
  await page.getByRole('button', { name: 'All', exact: true }).click();
  await expect(page.getByText('Showing 4 of 4 results')).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(360);
  await page.getByRole('button', { name: 'Details for line 2' }).click();
  await expect(page.getByRole('dialog')).toContainText('LLPIN breakdown');
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(360);
});

test('opens methodology and privacy pages', async ({ page }) => {
  await page.goto('/');
  const nav = page.getByRole('navigation', { name: 'Main navigation' });
  await nav.getByRole('link', { name: 'Methodology' }).click();
  await expect(page.getByRole('heading', { name: 'Methodology', exact: true })).toBeVisible();
  await nav.getByRole('link', { name: 'Privacy' }).click();
  await expect(page.getByRole('heading', { name: 'Privacy', exact: true })).toBeVisible();
});

test('downloads the currently filtered results as CSV', async ({ page }) => {
  test.skip(process.env.PLAYWRIGHT_API_SERVER !== '1' && process.env.PLAYWRIGHT_PHASE6 !== '1', 'Requires the built frontend and API server.');
  await page.goto('/');
  await page.getByRole('button', { name: 'Mixed list' }).click();
  await page.getByRole('button', { name: 'Validate identifiers' }).click();
  await expect(page.getByText('Showing 4 of 4 results')).toBeVisible();
  await page.getByRole('button', { name: 'Invalid', exact: true }).click();
  await expect(page.getByText('Showing 1 of 4 results')).toBeVisible();
  const pendingDownload = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Download CSV' }).click();
  const download = await pendingDownload;
  expect(download.suggestedFilename()).toBe('results.csv');
  const chunks = [];
  for await (const chunk of await download.createReadStream()) chunks.push(chunk);
  const bytes = Buffer.concat(chunks);
  expect([...bytes.subarray(0, 3)]).toEqual([0xef, 0xbb, 0xbf]);
  const csv = bytes.toString('utf8');
  expect(csv).toContain('INVALID123');
  expect(csv).not.toContain('L17110MH1973PLC019786');
});
