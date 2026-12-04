import { chromium } from './tooling/node_modules/playwright/index.mjs';
import fs from 'node:fs/promises';
import path from 'node:path';

const root = path.resolve('audit/phase1');
const output = path.join(root, 'evidence/browser-audit.json');
const shots = path.join(root, 'screenshots');
await fs.mkdir(shots, { recursive: true });
const browser = await chromium.launch({ headless: true, executablePath: 'C:/Users/aayaa/AppData/Local/ms-playwright/chromium-1255/chrome-win64/chrome.exe' });
const results = [];
for (const [size, viewport, mobile] of [
  ['desktop', { width: 1440, height: 900 }, false],
  ['tablet', { width: 820, height: 1180 }, true],
  ['mobile', { width: 390, height: 844 }, true],
]) {
  const context = await browser.newContext({ viewport, isMobile: mobile, hasTouch: mobile, deviceScaleFactor: 1 });
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  for (const route of ['/login', '/dashboard', '/chat', '/knowledge-graph', '/how-it-works']) {
    const response = await page.goto('http://127.0.0.1:3000' + route, { waitUntil: 'domcontentloaded', timeout: 15000 });
    await page.waitForTimeout(650);
    await page.screenshot({ path: path.join(shots, `${size}-${route.slice(1)}.png`), fullPage: true });
    results.push({ size, route, http: response?.status(), title: await page.title(), heading: await page.locator('h1').allTextContents(), horizontalOverflow: await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), bodyWidth: await page.evaluate(() => document.documentElement.scrollWidth), viewportWidth: viewport.width, visibleNav: await page.locator('nav a:visible').allTextContents(), buttons: await page.locator('button:visible').allTextContents(), errors: [...errors] });
    errors.length = 0;
  }
  if (size === 'desktop') {
    await page.goto('http://127.0.0.1:3000/login');
    await page.keyboard.press('Tab');
    results.push({ size, test: 'first-tab', focus: await page.evaluate(() => ({ tag: document.activeElement?.tagName, text: document.activeElement?.getAttribute('aria-label') || document.activeElement?.id })) });
    await page.locator('#email').fill('admin@codesmiths.ai');
    await page.locator('#password').fill('arbitrary-password');
    await page.getByRole('button', { name: /sign in/i }).click();
    await page.waitForURL('**/dashboard', { timeout: 6000 });
    results.push({ size, test: 'login', outcome: page.url() });
    await page.goto('http://127.0.0.1:3000/chat');
    await page.getByRole('button', { name: /new session/i }).click();
    results.push({ size, test: 'new-session', url: page.url(), historyCount: await page.locator('aside button').count() });
  }
  if (size === 'mobile') {
    await page.goto('http://127.0.0.1:3000/knowledge-graph');
    const canvas = page.locator('.cursor-grab').first();
    results.push({ size, test: 'graph-touch', exists: await canvas.count(), touchAction: await canvas.evaluate(e => getComputedStyle(e).touchAction) });
  }
  await context.close();
}
await fs.writeFile(output, JSON.stringify(results, null, 2));
await browser.close();
console.log(output);



