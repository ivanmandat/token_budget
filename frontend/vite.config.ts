import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  base: '/budget/',
  server: {
    port: parseInt(process.env.FRONTEND_PORT || '3000'),
    host: process.env.FRONTEND_HOST || '0.0.0.0',
    allowedHosts: [
      'llm.krit.pro',
      'localhost',
      '127.0.0.1',
      '10.118.133.145'
    ],
    proxy: {
      '/api': {
        target: `http://localhost:${process.env.BACKEND_PORT || '8000'}`,
        changeOrigin: true
      }
    }
  }
})

