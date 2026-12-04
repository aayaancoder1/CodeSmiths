import { chromium } from '../phase1/tooling/node_modules/playwright/index.mjs';
import AxeBuilder from '../phase1/tooling/node_modules/@axe-core/playwright/dist/index.mjs';

const base = 'http://127.0.0.1:43177';
const browser = await chromium.launch({ headless: true });
const results = [];
for (const theme of ['light', 'dark']) {
  const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const page = await context.newPage();
  await page.addInitScript(value => localStorage.setItem('codesmiths.theme.preference', value), theme);
  for (const route of ['login', 'onboarding', 'dashboard', 'chat', 'documents', 'knowledge-graph', 'how-it-works']) {
    await page.goto(`${base}/${route}`);
    await page.locator('h1').first().waitFor();
    const horizontalOverflow = await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1);
    const actualTheme = await page.locator('html').getAttribute('data-theme');
    const axe = await new AxeBuilder({ page }).analyze();
    results.push({ route, theme, actualTheme, horizontalOverflow, axe: axe.violations.map(v => ({ id: v.id, impact: v.impact, nodes: v.nodes.length })) });
  }
  await context.close();
}
const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
await page.goto(`${base}/login`);
await page.getByRole('link', { name: /Take the guided tour/ }).click();
await page.getByRole('button', { name: /Continue/ }).click();
await page.reload();
const onboardingPersists = await page.getByRole('heading', { name: 'Your demo workspace' }).isVisible();
await page.goto(`${base}/login`);
await page.getByRole('link', { name: /Explore the demo/ }).click();
const enteredDemo = new URL(page.url()).pathname === '/dashboard';
await page.getByRole('button', { name: 'Open navigation' }).click();
const navOpened = await page.getByRole('navigation', { name: 'Primary' }).isVisible();
await page.keyboard.press('Escape');
const navClosed = !(await page.getByRole('navigation', { name: 'Primary' }).isVisible());
await page.goto(`${base}/knowledge-graph`);
await page.getByRole('button', { name: /Redis Cluster Infrastructure/ }).click();
const graphSelection = await page.getByRole('heading', { name: 'Redis Cluster' }).isVisible();
await browser.close();
console.log(JSON.stringify({ results, journeys: { onboardingPersists, enteredDemo, navOpened, navClosed, graphSelection } }, null, 2));
