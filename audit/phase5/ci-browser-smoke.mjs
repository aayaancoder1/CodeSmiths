import { spawn } from 'node:child_process';
import assert from 'node:assert/strict';
import { chromium } from 'playwright';
import AxeBuilder from '@axe-core/playwright';

const base = 'http://127.0.0.1:43177';
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--host', '127.0.0.1', '--port', '43177', '--strictPort'], {
  cwd: process.cwd(), stdio: 'ignore', shell: false,
});
let browser;
try {
  let ready = false;
  for (let attempt = 0; attempt < 60; attempt += 1) {
    if (server.exitCode !== null) throw new Error(`Vite exited with ${server.exitCode}`);
    try { if ((await fetch(`${base}/login`)).ok) { ready = true; break; } } catch { /* Startup not complete. */ }
    await new Promise(resolve => setTimeout(resolve, 500));
  }
  if (!ready) throw new Error('Vite did not become ready within 30 seconds');
  await fetch(`${base}/src/main.jsx`);
  browser = await chromium.launch({ headless: true });
  for (const width of [1440, 390, 320]) {
    for (const theme of ['light', 'dark']) {
      const context = await browser.newContext({ viewport: { width, height: 900 } });
      await context.addInitScript(value => localStorage.setItem('codesmiths.theme.preference', value), theme);
      const page = await context.newPage();
      page.setDefaultTimeout(60000);
      await page.goto(`${base}/login`, { waitUntil: 'commit', timeout: 60000 });
      await page.getByRole('heading', { level: 1 }).waitFor();
      assert.equal(await page.locator('html').getAttribute('data-theme'), theme);
      await page.getByRole('link', { name: 'Explore the demo' }).click();
      await page.getByRole('navigation', { name: 'Primary' }).waitFor({ state: width < 1024 ? 'hidden' : 'visible' });
      if (width < 1024) {
        const trigger = page.getByRole('button', { name: 'Open navigation' });
        await trigger.click();
        await page.getByRole('navigation', { name: 'Primary' }).waitFor({ state: 'visible' });
        await page.keyboard.press('Escape');
        await page.getByRole('navigation', { name: 'Primary' }).waitFor({ state: 'hidden' });
        assert.equal(await trigger.evaluate(element => document.activeElement === element), true);
      }
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false);
      const { violations } = await new AxeBuilder({ page }).analyze();
      assert.deepEqual(violations.map(issue => issue.id), [], `${width}px ${theme} accessibility violations`);
      await context.close();
      console.log(`Browser smoke passed: ${width}px ${theme}`);
    }
  }
} finally {
  await browser?.close();
  server.kill();
}
