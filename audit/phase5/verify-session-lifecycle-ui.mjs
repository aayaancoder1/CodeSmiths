import { chromium } from 'playwright';
import { randomBytes } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import assert from 'node:assert/strict';

const base = 'http://127.0.0.1:43179';
const suffix = Date.now();
const email = `session-ui-${suffix}@example.com`;
const password = randomBytes(24).toString('base64url');
const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
page.setDefaultTimeout(30000);
try {
  await page.goto(`${base}/login`);
  await page.getByRole('button', { name: 'Create an account' }).click();
  await page.getByLabel('Workspace name').fill(`Session UI ${suffix}`);
  await page.getByLabel('Email', { exact: true }).fill(email);
  await page.getByLabel('Password', { exact: true }).fill(password);
  await page.getByRole('button', { name: 'Create workspace' }).click();
  await page.getByRole('heading', { name: 'Your workspace is ready' }).waitFor();
  await page.goto(`${base}/members`);
  await page.getByRole('heading', { name: 'Members', exact: true }).waitFor();
  await page.reload();
  await page.getByLabel('Member email').waitFor();
  await page.screenshot({ path: 'audit/phase5/screenshots/session-persisted-light-1440.png', fullPage: true });

  const rotated = await page.request.post(`${base}/api/backend/auth/rotate`, { headers: { Origin: base } });
  assert.equal(rotated.status(), 200);
  await page.reload();
  await page.getByLabel('Member email').waitFor();

  // This account was just created in the isolated local Compose database.
  const sql = `UPDATE auth_sessions SET expires_at = now() - interval '1 second' WHERE revoked_at IS NULL AND user_id IN (SELECT id FROM users WHERE email = '${email}')`;
  execFileSync('docker', ['exec', 'codesmiths-phase4-local-postgres-1', 'psql', '-U', 'codesmiths_test', '-d', 'codesmiths_test', '-c', sql], { stdio: 'pipe' });
  await page.reload();
  await page.getByText('Sign in to manage a local workspace.').waitFor();

  await page.goto(`${base}/login`);
  await page.getByLabel('Email', { exact: true }).fill(email);
  await page.getByLabel('Password', { exact: true }).fill(password);
  await page.getByRole('button', { name: 'Sign in', exact: true }).click();
  await page.getByRole('heading', { name: 'Documents', exact: true }).waitFor();
  await page.evaluate(() => localStorage.setItem('codesmiths.theme.preference', 'dark'));
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`${base}/members`);
  await page.getByLabel('Member email').waitFor();
  const revoked = await page.request.post(`${base}/api/backend/auth/logout`, { headers: { Origin: base } });
  assert.equal(revoked.status(), 204);
  await page.reload();
  await page.getByText('Sign in to manage a local workspace.').waitFor();
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false);
  await page.screenshot({ path: 'audit/phase5/screenshots/session-revoked-dark-390.png', fullPage: true });
  console.log('Cookie persistence, rotation, expiry and revocation passed in the isolated browser journey.');
} finally {
  await browser.close();
}
