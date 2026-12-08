import { chromium } from 'playwright';
import { randomBytes } from 'node:crypto';
import assert from 'node:assert/strict';

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
page.setDefaultTimeout(30000);
try {
  const suffix = Date.now();
  await page.goto('http://127.0.0.1:43179/login', { waitUntil: 'domcontentloaded' });
  await page.getByRole('button', { name: 'Create an account' }).click();
  await page.getByLabel('Workspace name').fill(`Invitation UI ${suffix}`);
  await page.getByLabel('Email', { exact: true }).fill(`invite-ui-${suffix}@example.com`);
  await page.getByLabel('Password', { exact: true }).fill(randomBytes(24).toString('base64url'));
  await page.getByRole('button', { name: 'Create workspace' }).click();
  await page.getByRole('heading', { name: 'Your workspace is ready' }).waitFor();
  await page.goto('http://127.0.0.1:43179/members');
  await page.getByRole('heading', { name: 'Members', exact: true }).waitFor();
  await page.getByLabel('Member email').fill(`member-${suffix}@example.com`);
  await page.getByRole('button', { name: 'Create invitation' }).click();
  await page.getByRole('heading', { name: `Invitation created for member-${suffix}@example.com` }).waitFor();
  const pending = page.getByRole('region', { name: 'Pending invitations' });
  await pending.getByText(`member-${suffix}@example.com`, { exact: false }).waitFor();
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false);
  await page.screenshot({ path: 'audit/phase5/screenshots/invitations-desktop-light.png', fullPage: true });

  await page.evaluate(() => localStorage.setItem('codesmiths.theme.preference', 'dark'));
  await page.setViewportSize({ width: 390, height: 844 });
  await page.reload({ waitUntil: 'domcontentloaded' });
  await pending.getByRole('button', { name: 'Revoke', exact: true }).click();
  await pending.getByRole('button', { name: 'Cancel' }).click();
  await pending.getByRole('button', { name: 'Revoke', exact: true }).click();
  await page.screenshot({ path: 'audit/phase5/screenshots/invitations-mobile-dark.png', fullPage: true });
  await pending.getByRole('button', { name: 'Confirm revoke' }).click();
  await pending.waitFor({ state: 'hidden' });
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false);
  console.log('Invitation creation, confirmation and revocation passed at desktop light and mobile dark sizes.');
} finally {
  await browser.close();
}
