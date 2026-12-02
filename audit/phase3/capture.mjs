import { chromium } from '../phase1/tooling/node_modules/playwright/index.mjs';
import fs from 'node:fs/promises';
import path from 'node:path';

const root = path.dirname(new URL(import.meta.url).pathname).replace(/^\/(\w:)/, '$1');
const browser = await chromium.launch({ headless: true });
const routes = ['login', 'onboarding', 'dashboard', 'chat', 'documents', 'knowledge-graph', 'how-it-works'];
const sizes = [1920, 1440, 1280, 1024, 768, 390, 320];
const errors = [];
for (const theme of ['light', 'dark']) {
  for (const width of sizes) {
    const page = await browser.newPage({ viewport: { width, height: 900 }, deviceScaleFactor: 1 });
    await page.addInitScript(value => localStorage.setItem('codesmiths.theme.preference', value), theme);
    page.on('pageerror', error => errors.push(`${theme}/${width}: ${error.message}`));
    for (const route of routes) {
      await page.goto(`http://127.0.0.1:43177/${route}`, { waitUntil: 'domcontentloaded' });
      await page.locator('h1').first().waitFor({ state: 'visible', timeout: 10000 });
      await page.waitForTimeout(400);
      const out = path.join(root, 'screenshots', theme, `${route}-${width}.png`);
      await fs.mkdir(path.dirname(out), { recursive: true });
      await page.screenshot({ path: out, fullPage: true });
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
      if (overflow) errors.push(`${theme}/${width}/${route}: horizontal overflow`);
    }
    await page.close();
  }
}
await browser.close();
console.log(JSON.stringify({ screenshots: routes.length * sizes.length * 2, errors }, null, 2));
