import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    host: true,
    port: 5173,
    proxy: {
      // Proxy API + admin calls to the FastAPI backend in dev.
      // Local backend runs on :8010 (8000 is a common conflict). Override with
      // VITE_API_PROXY if your backend listens elsewhere.
      "/api": {
        target: process.env.VITE_API_PROXY ?? "http://127.0.0.1:8010",
        changeOrigin: true,
      },
      "/admin": {
        target: process.env.VITE_API_PROXY ?? "http://127.0.0.1:8010",
        changeOrigin: true,
      },
    },
  },
});
