import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api/cases": "http://localhost:8001",
      "/api/analysis": "http://localhost:8002",
    },
  },
});
