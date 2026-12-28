# AGENTS.md (Next.js)
Stack: Next.js 16 App Router · React 19.2 · TypeScript strict · Tailwind 4
Commands: `npm ci` · `npm run lint` · `npx tsc --noEmit` · `npm test` · `npm run build` (then `npm run start` to verify caching)
Rules: Server Components by default; `"use client"` only at leaves; authenticate, authorize and validate inside every Server Action and route handler; secrets in `server-only` modules; `await params`; `proxy.ts` not `middleware.ts`; explicit `cacheLife` and tags on `"use cache"`.
Skills to use: nextjs, nextjs-caching, nextjs-auth, nextjs-deploy-seo, nextjs-testing, nextjs-observability.
