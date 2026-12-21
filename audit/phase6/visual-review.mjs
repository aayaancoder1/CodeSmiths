import { chromium } from 'playwright';
import AxeBuilder from '@axe-core/playwright';
import { randomBytes } from 'node:crypto';
import assert from 'node:assert/strict';

const base = 'https://codesmiths.test:18443';
const browser = await chromium.launch({ headless: true });
const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
const page = await context.newPage();
page.setDefaultTimeout(90000);
const results = [];
const errors = [];
page.on('pageerror', error => errors.push(error.message));

async function capture(name, route, width = 1440, theme = 'light') {
  await page.setViewportSize({ width, height: 900 });
  await page.goto(`${base}${route}`);
  await page.locator('h1').first().waitFor();
  const picker = page.getByLabel('Theme preference');
  assert.equal(await picker.count(), 1, `${name} theme control missing`);
  await picker.selectOption(theme);
  await page.waitForTimeout(250);
  const resolvedTheme = await page.locator('html').getAttribute('data-theme');
  assert.equal(resolvedTheme, theme, `${name} theme did not apply`);
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1);
  const heading = await page.locator('h1').first().innerText();
  const axe = await new AxeBuilder({ page }).analyze();
  await page.screenshot({ path: `/out/${name}-${theme}-${width}.png`, fullPage: true });
  results.push({ name, route, width, theme, resolvedTheme, heading, overflow, axe: axe.violations.map(item => item.id) });
  assert.equal(overflow, false, `${name} ${width}px overflow`);
}

try {
  for (const [name, route] of [['entry', '/login'], ['demo-onboarding', '/onboarding'], ['demo-home', '/dashboard'], ['demo-documents', '/documents'], ['demo-ask', '/chat'], ['demo-graph', '/knowledge-graph']]) {
    await capture(name, route);
  }
  await capture('entry', '/login', 390, 'dark');
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto(`${base}/login`);
  await page.getByRole('button', { name: 'Create an account' }).click();
  await page.getByLabel('Workspace name').fill(`Phase 6 visual review ${Date.now()}`);
  await page.getByLabel('Email', { exact: true }).fill(`phase6-review-${Date.now()}@example.com`);
  await page.getByLabel('Password', { exact: true }).fill(randomBytes(24).toString('base64url'));
  await page.getByRole('button', { name: 'Create workspace' }).click();
  try {
    await page.getByRole('heading', { name: 'Your workspace is ready' }).waitFor({ timeout: 15000 });
  } catch (error) {
    const alerts = await page.getByRole('alert').allInnerTexts();
    throw new Error(`Workspace registration did not complete: ${JSON.stringify({ url: page.url(), alerts, headings: await page.locator('h1,h2').allInnerTexts() })}`, { cause: error });
  }
  for (const [name, route] of [['workspace-onboarding', '/onboarding'], ['workspace-home', '/dashboard'], ['workspace-documents', '/documents'], ['workspace-ask', '/chat'], ['workspace-graph', '/knowledge-graph'], ['workspace-members', '/members'], ['workspace-account', '/login']]) {
    await capture(name, route);
  }
  for (const [name, route] of [['workspace-documents', '/documents'], ['workspace-ask', '/chat'], ['workspace-graph', '/knowledge-graph'], ['workspace-members', '/members']]) {
    await capture(name, route, 390, 'dark');
  }
  await capture('workspace-documents', '/documents', 768, 'light');
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await capture('reduced-motion-documents', '/documents', 390, 'dark');
  await page.keyboard.press('Tab');
  assert.equal(await page.evaluate(() => document.activeElement !== document.body), true);
  assert.deepEqual(errors, []);
  console.log(JSON.stringify(results));
} finally {
  await browser.close();
}
