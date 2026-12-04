import { randomBytes } from 'node:crypto';
import { existsSync, writeFileSync } from 'node:fs';

const path = new URL('../.env', import.meta.url);
if (existsSync(path)) throw new Error('Refusing to replace the existing .env');
const secret = () => randomBytes(32).toString('hex');
const postgres = secret();
const redis = secret();
const neo4j = secret();
writeFileSync(path, [
  'ENVIRONMENT=testing',
  'POSTGRES_USER=codesmiths_test',
  `POSTGRES_PASSWORD=${postgres}`,
  'POSTGRES_HOST=127.0.0.1',
  'POSTGRES_PORT=15432',
  'POSTGRES_DB=codesmiths_test',
  'REDIS_HOST=127.0.0.1',
  'REDIS_PORT=16379',
  `REDIS_PASSWORD=${redis}`,
  `NEO4J_PASSWORD=${neo4j}`,
  'NEO4J_URI=bolt://127.0.0.1:17687',
  'QDRANT_URL=http://127.0.0.1:16333',
  `SECRET_KEY=${secret()}`,
  `P4_POSTGRES_PASSWORD=${postgres}`,
  `P4_REDIS_PASSWORD=${redis}`,
  `P4_NEO4J_PASSWORD=${neo4j}`,
  '',
].join('\n'), { mode: 0o600, flag: 'wx' });
console.log('Created ignored root .env with isolated local credentials.');
