import { expect, test } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

test.skip(process.env.PLAYWRIGHT_PHASE6 !== '1', 'Requires the isolated fixture-backed API server.');

test('API failure keeps input and retry succeeds', async ({ page }) => {
  let attempts = 0;
  await page.route('**/api/v1/validate', async (route) => {
    attempts += 1;
    if (attempts === 1) await route.fulfill({ status: 503, json: { success: false, error: { message: 'Service unavailable.' } } });
    else await route.continue();
  });
  await page.goto('/');
  const input = page.getByLabel('CIN or LLPIN input');
  await input.fill('AAA-1234');
  await page.getByRole('button', { name: 'Validate identifiers' }).click();
  await expect(page.getByRole('alert').filter({ hasText: 'Service unavailable.' })).toBeVisible();
  await expect(input).toHaveValue('AAA-1234');
  await page.getByRole('button', { name: 'Try again' }).click();
  await expect(page.getByText('Showing 1 of 1 results')).toBeVisible();
  expect(attempts).toBe(2);
});

test('lookup runs only on click using the fixture provider', async ({ page }) => {
  let lookups = 0;
  page.on('request', (request) => { if (new URL(request.url()).pathname === '/api/v1/lookup') lookups += 1; });
  await page.goto('/');
  await page.getByLabel('CIN or LLPIN input').fill('U12345MH2020PTC123456');
  await page.getByRole('button', { name: 'Validate identifiers' }).click();
  await page.getByRole('button', { name: 'Details for line 1' }).click();
  const dialog = page.getByRole('dialog');
  await expect(dialog.getByText('CIN breakdown')).toBeVisible();
  expect(lookups).toBe(0);
  await dialog.getByRole('button', { name: 'Fetch company details' }).click();
  await expect(dialog.getByText('Example Private Limited')).toBeVisible();
  await expect(dialog.getByText(/linked this identifier/)).toBeVisible();
  expect(lookups).toBe(1);
});

test('keyboard navigation, focus return and labels', async ({ page }) => {
  await page.goto('/');
  await page.keyboard.press('Tab');
  await expect(page.getByRole('link', { name: 'Skip to content' })).toBeFocused();
  await page.keyboard.press('Enter');
  const input = page.getByLabel('CIN or LLPIN input');
  await input.focus();
  await page.keyboard.type('AAA-1234');
  await page.keyboard.press('Control+Enter');
  const details = page.getByRole('button', { name: 'Details for line 1' });
  await expect(details).toBeVisible();
  await details.focus();
  await page.keyboard.press('Enter');
  const dialog = page.getByRole('dialog', { name: 'Identifier details' });
  await expect(dialog.getByRole('button', { name: 'Close details' })).toBeFocused();
  await page.keyboard.press('Shift+Tab');
  await expect(dialog.getByRole('button', { name: 'Fetch company details' })).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(dialog.getByRole('button', { name: 'Close details' })).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(details).toBeFocused();
});

test('sampled controls, labels and status colours meet normal-text contrast', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('button', { name: 'Mixed list' }).click();
  await page.getByRole('button', { name: 'Validate identifiers' }).click();
  await expect(page.getByText('Showing 4 of 4 results')).toBeVisible();
  const ratios = await page.evaluate(() => {
    function luminance(color) {
      const channels = color.match(/[\d.]+/g).slice(0, 3).map(Number).map((n) => {
        const c = n / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
      });
      return channels[0] * 0.2126 + channels[1] * 0.7152 + channels[2] * 0.0722;
    }
    function contrast(element) {
      const style = getComputedStyle(element);
      let background = element;
      while (background && ['rgba(0, 0, 0, 0)', 'transparent'].includes(getComputedStyle(background).backgroundColor)) background = background.parentElement;
      const a = luminance(style.color), b = luminance(background ? getComputedStyle(background).backgroundColor : 'rgb(255, 255, 255)');
      return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    }
    const button = [...document.querySelectorAll('button')].find((el) => el.textContent.includes('Validate identifiers'));
    const badges = [...document.querySelectorAll('span')].filter((el) => ['Format valid', 'Invalid', 'Not checked'].includes(el.textContent.trim()));
    const text = [...document.querySelectorAll('h1, h2, label[for="identifiers"], #input-help span')];
    return [contrast(button), ...badges.map(contrast), ...text.map(contrast)];
  });
  expect(ratios.length).toBeGreaterThan(3);
  for (const ratio of ratios) expect(ratio).toBeGreaterThanOrEqual(4.5);
  test.info().annotations.push({ type: 'contrast', description: `Lowest sampled ratio ${Math.min(...ratios).toFixed(2)}:1` });
  console.log(`Lowest sampled text contrast: ${Math.min(...ratios).toFixed(2)}:1`);
});

test('automated WCAG checks cover checker, results, details and information pages', async ({ page }) => {
  test.setTimeout(90000);
  async function check() {
    const report = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa']).analyze();
    expect(report.violations).toEqual([]);
  }
  await page.goto('/');
  await check();
  await page.getByRole('button', { name: 'Mixed list' }).click();
  await page.getByRole('button', { name: 'Validate identifiers' }).click();
  await expect(page.getByText('Showing 4 of 4 results')).toBeVisible();
  await check();
  await page.getByRole('button', { name: 'Details for line 1' }).click();
  await check();
  await page.keyboard.press('Escape');
  await page.setViewportSize({ width: 360, height: 844 });
  await check();
  await page.goto('/methodology/');
  await check();
  await page.goto('/privacy/');
  await check();
});
