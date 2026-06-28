var _a, _b;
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
                target: (_a = process.env.VITE_API_PROXY) !== null && _a !== void 0 ? _a : "http://127.0.0.1:8010",
                changeOrigin: true,
            },
            "/admin": {
                target: (_b = process.env.VITE_API_PROXY) !== null && _b !== void 0 ? _b : "http://127.0.0.1:8010",
                changeOrigin: true,
            },
        },
    },
});
