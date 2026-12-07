import { chromium } from '../phase1/tooling/node_modules/playwright/index.mjs';
import { randomBytes } from 'node:crypto';
import assert from 'node:assert/strict';

// Browser layout check with synthetic API catalog pages. The separate HTTP
// smoke exercises the real database-backed pagination and tenant boundaries.
const documents = Array.from({ length: 27 }, (_, index) => ({
  id: `synthetic-document-${index}`, title: `Document ${index + 1}`,
  current_version: 1, updated_at: '2026-12-07T00:00:00Z',
}));
const conversations = Array.from({ length: 51 }, (_, index) => ({
  id: `synthetic-conversation-${index}`, title: `Inquiry ${index}`,
  created_at: '2026-12-07T00:00:00Z', updated_at: '2026-12-07T00:00:00Z',
}));
const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 390, height: 900 } });
page.setDefaultTimeout(30000);
try {
  const suffix = Date.now();
  await page.goto('http://127.0.0.1:43179/login');
  await page.getByRole('button', { name: 'Create an account' }).click();
  await page.getByLabel('Workspace name').fill(`Pagination UI ${suffix}`);
  await page.getByLabel('Email', { exact: true }).fill(`pagination-ui-${suffix}@example.com`);
  await page.getByLabel('Password', { exact: true }).fill(randomBytes(24).toString('base64url'));
  await page.getByRole('button', { name: 'Create workspace' }).click();
  await page.getByRole('heading', { name: 'Your workspace is ready' }).waitFor();

  await page.route('**/api/backend/documents?*', route => {
    const url = new URL(route.request().url());
    const skip = Number(url.searchParams.get('skip'));
    const limit = Number(url.searchParams.get('limit'));
    return route.fulfill({ json: documents.slice(skip, skip + limit) });
  });
  await page.route('**/api/backend/jobs/status?*', route => route.fulfill({ json: [] }));
  await page.route('**/api/backend/api/conversations?*', route => {
    const url = new URL(route.request().url());
    const offset = Number(url.searchParams.get('offset'));
    const limit = Number(url.searchParams.get('limit'));
    return route.fulfill({ json: conversations.slice(offset, offset + limit) });
  });
  await page.route('**/api/backend/api/conversations/*/messages?*', route => route.fulfill({ json: [] }));

  await page.goto('http://127.0.0.1:43179/documents');
  const pages = page.getByRole('navigation', { name: 'Document pages' });
  await page.getByRole('button', { name: 'Document 1', exact: true }).waitFor();
  assert.equal(await page.getByRole('button', { name: 'Document 26', exact: true }).count(), 0);
  await pages.getByRole('button', { name: 'Next' }).click();
  await pages.getByText('Page 2').waitFor();
  await page.getByRole('button', { name: 'Document 26', exact: true }).waitFor();
  assert.equal(await page.getByRole('button', { name: 'Document 1', exact: true }).count(), 0);
  assert.equal(await pages.getByRole('button', { name: 'Next' }).isDisabled(), true);
  await page.screenshot({ path: 'audit/phase5/screenshots/pagination-documents-mobile.png', fullPage: true });
  await pages.getByRole('button', { name: 'Previous' }).click();
  await page.getByRole('button', { name: 'Document 1', exact: true }).waitFor();

  await page.goto('http://127.0.0.1:43179/chat');
  await page.getByRole('heading', { name: 'Explore your knowledge' }).waitFor();
  await page.getByRole('button', { name: 'Load older inquiries' }).click();
  await page.waitForFunction(() => [...document.querySelectorAll('option')].some(option => option.textContent === 'Inquiry 50'));
  assert.equal(await page.getByRole('button', { name: 'Load older inquiries' }).count(), 0);
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false);
  await page.screenshot({ path: 'audit/phase5/screenshots/pagination-chat-mobile.png', fullPage: true });
  console.log('Document and conversation pagination controls passed at 390 px with synthetic catalog pages.');
} finally {
  await browser.close();
}
