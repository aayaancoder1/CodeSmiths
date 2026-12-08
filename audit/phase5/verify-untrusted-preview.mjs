import { chromium } from 'playwright';
import { randomBytes } from 'node:crypto';
import assert from 'node:assert/strict';

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
page.setDefaultTimeout(30000);
try {
  const suffix = Date.now();
  const payload = '<img src=x onerror="window.__codesmiths_xss=1">';
  await page.goto('http://127.0.0.1:43179/login', { waitUntil: 'domcontentloaded' });
  await page.getByRole('button', { name: 'Create an account' }).click();
  await page.getByLabel('Workspace name').fill(`Preview XSS ${suffix}`);
  await page.getByLabel('Email', { exact: true }).fill(`preview-xss-${suffix}@example.com`);
  await page.getByLabel('Password', { exact: true }).fill(randomBytes(24).toString('base64url'));
  await page.getByRole('button', { name: 'Create workspace' }).click();
  await page.getByRole('heading', { name: 'Your workspace is ready' }).waitFor();
  await page.goto('http://127.0.0.1:43179/documents');
  await page.getByLabel('Upload document', { exact: true }).setInputFiles({
    name: 'untrusted-preview.txt', mimeType: 'text/plain', buffer: Buffer.from(`Synthetic source. ${payload}`),
  });
  await page.getByRole('row').filter({ hasText: 'untrusted-preview.txt' }).getByRole('button', { name: 'untrusted-preview.txt' }).click();
  await page.getByText(payload, { exact: false }).waitFor();
  assert.equal(await page.evaluate(() => window.__codesmiths_xss), undefined);
  assert.equal(await page.locator('img[src="x"]').count(), 0);
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false);
  console.log('Untrusted document preview rendered literal markup without executing it at 390 px.');
} finally {
  await browser.close();
}
