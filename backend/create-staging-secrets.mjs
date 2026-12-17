import { randomBytes } from 'node:crypto';
import { mkdirSync, writeFileSync } from 'node:fs';

const dir = new URL('../.local-staging/', import.meta.url);
mkdirSync(dir, { recursive: true, mode: 0o700 });
for (const name of ['SECRET_KEY', 'OPS_METRICS_TOKEN']) {
  try {
    writeFileSync(new URL(name, dir), randomBytes(48).toString('hex'), { flag: 'wx', mode: 0o600 });
  } catch (error) {
    if (error.code !== 'EEXIST') throw error;
  }
}
try {
  writeFileSync(new URL('GEMINI_API_KEY', dir), '', { flag: 'wx', mode: 0o600 });
} catch (error) {
  if (error.code !== 'EEXIST') throw error;
}
console.log('Isolated staging secret files are ready.');
