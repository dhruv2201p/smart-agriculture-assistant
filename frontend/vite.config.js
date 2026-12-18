import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// In local dev, proxy all `/api/*` requests to the local FastAPI server.
// In production on Vercel, vercel.json rewrites `/api/*` to `api/index.py`.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    host: true,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true
      }
    }
  }
})
