# AGENTS.md (Vite)
Stack: Vite 8 (Rolldown) · TypeScript · Vitest · Node 20.19+/22.12+ (prefer LTS 24/26)
Commands: `npm ci` · `npm run dev` · `npm run build` · `npm run preview` · `npx vitest run`
Rules: only `VITE_*` vars reach the client and are public; use `build.rolldownOptions`, not `rollupOptions`; import assets, do not hard-code paths; keep plugins few; analyse the bundle before adding libraries; hidden source maps only.
Skills to use: vite, vite-plugins-ssr, vite-library-mode, vitest-testing.
