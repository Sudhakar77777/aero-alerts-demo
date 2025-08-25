// admin_dashboard/frontend/vite.config.js
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',               // Allow external access (e.g. from your browser)
    port: 5173,                    // Vite dev server port
    strictPort: true,
    proxy: {
      '/api': {
        target: 'http://localhost:8005', // backend service name from docker-compose
        changeOrigin: true,
        secure: false
      }
    }
  }
});

// export default defineConfig({
//   plugins: [react()],
//   server: {
//     proxy: {
//       '/api': 'http://localhost:8005'
//     }
//   }
// });
