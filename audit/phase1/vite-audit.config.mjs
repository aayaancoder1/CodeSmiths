import base from '../../vite.config.js';
export default { ...base, cacheDir: 'audit/phase1/vite-cache', server: { ...base.server, host: '127.0.0.1', port: 3000, strictPort: true } };
