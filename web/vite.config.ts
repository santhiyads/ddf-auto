import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// `npm run dev` (port 5173) sends /api to the Python backend (src/web_api.py, config.WEB_PORT).
// START_WEB.bat builds the page into web/dist, which the backend serves itself - no dev server needed.
export default defineConfig({
  plugins: [react()],
  server: { proxy: { "/api": "http://127.0.0.1:8600" } },
});
