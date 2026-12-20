import { chromium } from 'playwright';
import AxeBuilder from '@axe-core/playwright';
import { randomBytes } from 'node:crypto';
import assert from 'node:assert/strict';

const base = 'https://codesmiths.test:18443';
const browser = await chromium.launch({ headless: true });
const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
const page = await context.newPage();
page.setDefaultTimeout(90000);
const errors = [];
page.on('pageerror', error => errors.push(error.message));
const suffix = Date.now();
try {
  const ready = await page.request.get(`${base}/api/backend/ready`);
  assert.equal(ready.status(), 200);
  await page.goto(`${base}/login`);
  await page.getByRole('button', { name: 'Create an account' }).click();
  await page.getByLabel('Workspace name').fill(`Staging browser ${suffix}`);
  await page.getByLabel('Email', { exact: true }).fill(`staging-browser-${suffix}@example.com`);
  await page.getByLabel('Password', { exact: true }).fill(randomBytes(24).toString('base64url'));
  await page.getByRole('button', { name: 'Create workspace' }).click();
  await page.getByRole('heading', { name: 'Your workspace is ready' }).waitFor();
  await page.goto(`${base}/documents`);
  await page.getByRole('heading', { name: 'Documents', exact: true }).waitFor();
  const [uploadResponse] = await Promise.all([
    page.waitForResponse(response => response.url().includes('/documents/upload')),
    page.getByLabel('Upload document', { exact: true }).setInputFiles({
      name: 'staging-browser-fixture.txt', mimeType: 'text/plain',
      buffer: Buffer.from('The synthetic recovery owner is the platform operations team. The test-only review period is seven days.'),
    }),
  ]);
  assert.equal(uploadResponse.status(), 201, await uploadResponse.text());
  const uploaded = await uploadResponse.json();
  await page.getByRole('row').filter({ hasText: 'staging-browser-fixture.txt' })
    .getByRole('cell', { name: 'completed', exact: true }).waitFor();
  const search = await page.request.post(`${base}/api/search`, {
    headers: { Origin: base }, data: { query: 'synthetic recovery owner platform operations team' },
  });
  assert.equal(search.status(), 200, await search.text());
  assert.ok((await search.json()).some(item => item.document_id === uploaded.document_id));
  await page.goto(`${base}/chat`);
  await page.getByLabel('Ask a question', { exact: true }).fill('Who owns synthetic recovery?');
  await page.getByRole('button', { name: 'Send question' }).click();
  const answer = page.locator('.ask-answer-text');
  await answer.waitFor();
  assert.match(await answer.innerText(), /platform operations team/i);
  const desktopA11y = await new AxeBuilder({ page }).analyze();
  assert.deepEqual(desktopA11y.violations.map(issue => issue.id), [], 'Desktop answer accessibility violations');
  const citation = page.locator('.ask-answer .ask-source').first();
  assert.match(await citation.innerText(), /staging-browser-fixture\.txt/);
  await citation.click();
  const inspector = page.getByRole('dialog', { name: 'Source inspector' });
  assert.match(await inspector.locator('blockquote').innerText(), /platform operations team/i);
  await page.screenshot({ path: '/out/staging-answer-light-1440.png', fullPage: true });
  await page.keyboard.press('Escape');
  assert.equal(await citation.evaluate(element => document.activeElement === element), true);
  await page.getByLabel('Theme preference').selectOption('dark');
  await page.setViewportSize({ width: 390, height: 900 });
  await citation.click();
  await page.waitForFunction(() => Math.abs(document.querySelector('.ask-inspector').getBoundingClientRect().left) < 2);
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false);
  assert.equal(await inspector.locator('blockquote').evaluate(element => element.scrollWidth > element.clientWidth + 1), false);
  const mobileA11y = await new AxeBuilder({ page }).analyze();
  assert.deepEqual(mobileA11y.violations.map(issue => issue.id), [], 'Mobile evidence accessibility violations');
  await page.screenshot({ path: '/out/staging-answer-dark-390.png', fullPage: true });
  await page.keyboard.press('Escape');
  await page.reload();
  await answer.waitFor();
  assert.match(await answer.innerText(), /platform operations team/i);
  await page.goto(`${base}/knowledge-graph`);
  await page.getByRole('heading', { name: 'Knowledge graph', exact: true }).waitFor();
  await page.goto(`${base}/documents`);
  for (const theme of ['light', 'dark']) {
    await page.getByLabel('Theme preference').selectOption(theme);
    for (const width of [1440, 768, 390, 320]) {
      await page.setViewportSize({ width, height: 900 });
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false);
      await page.screenshot({ path: `/out/staging-${theme}-${width}.png`, fullPage: true });
    }
  }
  assert.deepEqual(errors, []);
  const logout = await page.request.post(`${base}/api/backend/auth/logout`, { headers: { Origin: base } });
  assert.equal(logout.status(), 204);
  await page.goto(`${base}/members`);
  await page.getByText('Sign in to manage a local workspace.').waitFor();
  console.log('Trusted HTTPS staging browser journey passed: registration, upload/indexing, grounded answer/citation, saved history, graph, themes, four widths, logout.');
} finally {
  await browser.close();
}
