import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    // Bind IPv4 so http://127.0.0.1:5173 matches health checks & proxy (Windows often defaults to ::1 only).
    host: "127.0.0.1",
    port: 5173,
    strictPort: true,
    proxy: {
      "/users": "http://127.0.0.1:8001",
      "/health": "http://127.0.0.1:8001",
    },
  },
});
