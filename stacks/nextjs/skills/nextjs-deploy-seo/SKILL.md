---
name: nextjs-deploy-seo
description: Use when deploying or hardening a Next.js 16 app: Docker standalone, Vercel vs self-hosting, proxy/CDN streaming, metadata and SEO, next/image and next/font, security headers, CSP and env vars.
---

# Next.js deployment, SEO and security

## Quick rules
- Pick the target against required features (Cache Components, proxy, handlers); static export supports none of the server features.
- Self-host with `output: "standalone"`: multi-stage image, non-root user, copy `.next/standalone`, `.next/static`, `public`, `HOSTNAME=0.0.0.0`, health check, pinned base image, no secrets in layers.
- `NEXT_PUBLIC_*` is inlined at build and public: never secrets, never per-deploy runtime values. Server secrets live in a `server-only` module validated at startup (zod); `.env*` files with secrets are never committed.
- Reverse proxy/CDN: disable response buffering so streaming works, forward `Host`/`X-Forwarded-*` (Server Action Origin check), cache `/_next/static/*` immutable, never cache personalised HTML.
- Multiple instances need a shared cache handler (Redis) and tag-invalidation coordination; run DB migrations as a separate backward-compatible step.
- Graceful shutdown on SIGTERM, liveness and readiness endpoints, heap limit below the container limit.
- Metadata: `metadataBase`, title template, `generateMetadata` sharing a cached loader with the page, canonical, Open Graph images; `sitemap.ts`, `robots.ts`; non-production gets `noindex` plus auth.
- Real status codes: `notFound()` 404, `permanentRedirect()` 308; one `h1`; links via `<Link>`; JSON-LD escaped (`<` as `\u003c`).
- `next/image`: `alt`, dimensions or `fill` + `sizes`, one `priority` image per route, strict `remotePatterns`; `next/font` self-hosted with CSS variables.
- Security headers via `headers()`: HSTS, nosniff, Referrer-Policy, frame protection, Permissions-Policy; CSP report-only first, nonce via `proxy.ts` only when dynamic rendering is acceptable.
- Guard SSRF (allowlist hosts, block private ranges), open redirects (relative paths only), XSS sinks; rate-limit auth and mutation endpoints.
- Keep Next and React on the latest patch; `npm audit` and image scan in CI.
- Release gate: lint, `tsc`, tests, `next build`, route table reviewed for unexpected dynamic/static, preview smoke test, rollback plan.

## Decision table
| Situation | Choose |
|---|---|
| Zero-ops with previews | Vercel |
| Kubernetes/ECS/Cloud Run | Docker standalone |
| Provider-native hosting | official adapter (verify feature parity) |
| Fully static marketing site | `output: "export"` |

## References
| File | Read when |
|---|---|
| `references/self-hosting-docker.md` | Dockerfile, proxy/CDN config, scaling, shutdown, CI/CD, Vercel notes |
| `references/metadata-seo-images.md` | Metadata API, sitemap/robots, canonical/hreflang, JSON-LD, `next/image`, `next/font` |
| `references/security-headers-env.md` | headers, CSP, env vars and secrets, SSRF/redirect/XSS review, rate limits |
