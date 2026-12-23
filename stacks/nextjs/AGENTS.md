# AGENTS.md (Next.js)
Stack: Next.js 16 App Router · React 19.2 · TypeScript strict · Tailwind 4
Commands: `npm ci` · `npm run lint` · `npx tsc --noEmit` · `npm test` · `npm run build`
Rules: Server Components by default; `"use client"` only at interactive leaves; validate and authorize inside every Server Action and route handler; secrets only in server-only modules; `await params`; use `proxy.ts`, not `middleware.ts`.
Skills to use: nextjs, nextjs-deploy-seo.
