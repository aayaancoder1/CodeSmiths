import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api/backend': {
        target: process.env.CODESMITHS_API_TARGET || 'http://127.0.0.1:18002',
        changeOrigin: true,
        rewrite: path => path.replace(/^\/api\/backend/, ''),
      },
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      }
    }
  }
})
