import { chromium } from '../phase1/tooling/node_modules/playwright/index.mjs';
import { randomBytes } from 'node:crypto';
import { mkdir, readFile } from 'node:fs/promises';
import assert from 'node:assert/strict';

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
page.setDefaultTimeout(30000);
const suffix = Date.now();
const errors = [];
page.on('pageerror', error => errors.push(error.message));
try {
  await page.goto('http://127.0.0.1:43179/login');
  await page.getByRole('button', { name: 'Create an account' }).click();
  await page.getByLabel('Workspace name').fill(`Format UI fixture ${suffix}`);
  await page.getByLabel('Email', { exact: true }).fill(`format-ui-${suffix}@example.com`);
  await page.getByLabel('Password', { exact: true }).fill(randomBytes(24).toString('base64url'));
  await page.getByRole('button', { name: 'Create workspace' }).click();
  await page.getByRole('heading', { name: 'Your workspace is ready' }).waitFor();
  await page.goto('http://127.0.0.1:43179/documents');
  await page.getByRole('heading', { name: 'Documents', exact: true }).waitFor();
  await page.getByText('No documents yet. Upload a file to start building your knowledge library.').waitFor();
  const upload = page.getByLabel('Upload document', { exact: true });
  assert.match(await upload.getAttribute('accept'), /\.docx/);
  assert.match(await page.locator('.workspace-document-actions').innerText(), /PDF, DOCX, TXT, Markdown/);
  if (process.argv[2]) {
    await upload.setInputFiles({
      name: 'browser-fixture.docx',
      mimeType: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
      buffer: await readFile(process.argv[2]),
    });
    await page.getByRole('row').filter({ hasText: 'browser-fixture.docx' }).getByRole('cell', { name: 'completed', exact: true }).waitFor({ timeout: 90000 });
    await page.getByRole('status').filter({ hasText: 'Document indexed and ready to search.' }).waitFor({ timeout: 15000 });
  }
  await mkdir('audit/phase5/screenshots', { recursive: true });
  for (const theme of ['light', 'dark']) {
    await page.getByLabel('Theme preference').selectOption(theme);
    for (const width of [1440, 390]) {
      await page.setViewportSize({ width, height: 900 });
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false);
      await page.screenshot({ path: `audit/phase5/screenshots/document-formats-${theme}-${width}.png`, fullPage: true });
    }
  }
  assert.deepEqual(errors, []);
  console.log('DOCX controls, light/dark rendering, and desktop/mobile width checks passed.');
} finally {
  await browser.close();
}
