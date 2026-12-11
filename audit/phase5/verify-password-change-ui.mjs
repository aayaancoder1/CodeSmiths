import { chromium } from 'playwright';
import { randomBytes } from 'node:crypto';
import assert from 'node:assert/strict';
import AxeBuilder from '@axe-core/playwright';

const base = 'http://127.0.0.1:43179';
const suffix = Date.now();
const email = `password-ui-${suffix}@example.com`;
const oldPassword = randomBytes(24).toString('base64url');
const newPassword = randomBytes(24).toString('base64url');
const browser = await chromium.launch({ headless: true });
const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
const page = await context.newPage();
page.setDefaultTimeout(30000);
try {
  await page.goto(`${base}/login`);
  await page.getByRole('button', { name: 'Create an account' }).click();
  await page.getByLabel('Workspace name').fill(`Password UI ${suffix}`);
  await page.getByLabel('Email', { exact: true }).fill(email);
  await page.getByLabel('Password', { exact: true }).fill(oldPassword);
  await page.getByRole('button', { name: 'Create workspace' }).click();
  await page.getByRole('heading', { name: 'Your workspace is ready' }).waitFor();
  await page.goto(`${base}/documents`);
  await page.getByRole('link', { name: 'Account' }).click();
  await page.getByRole('heading', { name: 'Change password' }).waitFor();
  await page.screenshot({ path: 'audit/phase5/screenshots/password-change-light-1440.png', fullPage: true });
  assert.deepEqual((await new AxeBuilder({ page }).analyze()).violations.map(issue => issue.id), []);

  await page.getByLabel('Current password').fill('incorrect');
  await page.getByLabel('New password').fill(newPassword);
  await page.getByRole('button', { name: 'Change password' }).click();
  await page.getByRole('alert').getByText('Current password is incorrect').waitFor();
  await page.getByRole('heading', { name: 'Your workspace is open' }).waitFor();

  await page.evaluate(() => localStorage.setItem('codesmiths.theme.preference', 'dark'));
  await page.setViewportSize({ width: 390, height: 844 });
  await page.reload();
  await page.getByRole('heading', { name: 'Change password' }).waitFor();
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false);
  await page.screenshot({ path: 'audit/phase5/screenshots/password-change-dark-390.png', fullPage: true });
  assert.deepEqual((await new AxeBuilder({ page }).analyze()).violations.map(issue => issue.id), []);
  await page.getByLabel('Current password').fill(oldPassword);
  await page.getByLabel('New password').fill(newPassword);
  await page.getByRole('button', { name: 'Change password' }).click();
  await page.getByRole('status').getByText('Password changed. Sign in again with your new password.').waitFor();
  assert.equal(await page.getByLabel('Email', { exact: true }).evaluate(element => element === document.activeElement), true);
  await page.getByLabel('Email', { exact: true }).fill(email);
  await page.getByLabel('Password', { exact: true }).fill(oldPassword);
  await page.getByRole('button', { name: 'Sign in', exact: true }).click();
  await page.getByRole('alert').getByText('Invalid email or password').waitFor();
  await page.getByLabel('Password', { exact: true }).fill(newPassword);
  await page.getByRole('button', { name: 'Sign in', exact: true }).click();
  await page.getByRole('heading', { name: 'Documents', exact: true }).waitFor();
  console.log('Password change, error recovery and forced sign-in passed in light desktop and dark mobile Chromium.');
} finally {
  await browser.close();
}
