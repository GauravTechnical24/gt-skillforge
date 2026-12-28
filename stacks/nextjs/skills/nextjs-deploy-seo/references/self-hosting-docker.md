# Deploying Next.js: Node server, Docker, adapters, scaling
Read when: choosing a deployment target, writing a Dockerfile for standalone output, configuring reverse proxy/CDN, multi-instance caching, graceful shutdown, health checks or CI/CD for Next.js 16.
Targets: Next.js 16.x (Adapters API added in 16.2: verify current adapter list), Node 24/26 LTS images, standalone output. Platform specifics change: verify with the provider's Next.js docs.

## Target decision table
| Target | When | Notes |
|---|---|---|
| Vercel | zero-ops, previews, ISR/Cache Components managed | env per environment; region near DB; protect previews |
| Node server (`next start`) | VMs, PaaS (Fly, Render, Railway, Heroku-likes) | full feature support |
| Docker (standalone) | Kubernetes, ECS, Cloud Run | smallest image; non-root |
| Platform adapters (Netlify, Cloudflare, AWS, etc.) | provider-native | via Adapters API/official adapters: verify feature parity (Cache Components, proxy, cache handlers) |
| Static export (`output: "export"`) | purely static site | no server features (no actions, handlers, `use cache` runtime, proxy, image optimization default loader) |
Check the "Platform Support" table in the use-cache and deploying docs before picking a host: Cache Components isn't supported with static export.

## Standalone Docker image
```dockerfile
# syntax=docker/dockerfile:1
FROM node:26-slim AS base
ENV NEXT_TELEMETRY_DISABLED=1
WORKDIR /app

FROM base AS deps
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm npm ci

FROM base AS build
COPY --from=deps /app/node_modules ./node_modules
COPY . .
# build-time public vars only; secrets are injected at runtime
ARG NEXT_PUBLIC_SITE_URL
ENV NEXT_PUBLIC_SITE_URL=$NEXT_PUBLIC_SITE_URL
RUN npm run build

FROM base AS runner
ENV NODE_ENV=production PORT=3000 HOSTNAME=0.0.0.0
RUN addgroup --system --gid 1001 nodejs && adduser --system --uid 1001 nextjs
COPY --from=build --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=build --chown=nextjs:nodejs /app/.next/static ./.next/static
COPY --from=build --chown=nextjs:nodejs /app/public ./public
USER nextjs
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=3s CMD node -e "fetch('http://127.0.0.1:3000/api/health').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"
CMD ["node", "server.js"]
```
`next.config.ts`: `output: "standalone"`. `NEXT_PUBLIC_*` are inlined at **build** time: the same image can't serve different public values per environment (use runtime config endpoint/server-rendered values instead). Pin base image by digest in production; `.dockerignore` for `.git`, `node_modules`, `.next`, `.env*`. Monorepos: set `outputFileTracingRoot` to the repo root. `sharp` is bundled by default for image optimization on Linux; verify libc compatibility (slim vs alpine).

## Runtime configuration
Read secrets from env at runtime in server-only modules, validated at startup (zod). Dynamic runtime values for client: pass via Server Component props or a `/api/config` handler; don't rely on `NEXT_PUBLIC_*` for per-deploy values. `deploymentId` (config) pins client/server skew handling across rolling deploys (verify behaviour), set to the git SHA.

## Reverse proxy and CDN
```nginx
location / {
  proxy_pass http://app:3000; proxy_http_version 1.1;
  proxy_set_header Host $host; proxy_set_header X-Forwarded-Proto $scheme; proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
  proxy_set_header Upgrade $http_upgrade; proxy_set_header Connection "upgrade";
  proxy_buffering off;                 # required to stream RSC/Suspense responses; also disable response buffering on CDNs/ALBs
}
location /_next/static/ { proxy_pass http://app:3000; add_header Cache-Control "public, max-age=31536000, immutable"; }
```
Streaming needs unbuffered responses and no gzip-buffering at the proxy (or flush-friendly compression). Forward `Host`/`X-Forwarded-Host` correctly (Server Actions Origin check). CDN caches `/_next/static/*` immutable; HTML only when fully static and no personalization (respect `Cache-Control` Next sends). `images` optimizer endpoint `/_next/image` is cacheable by CDN keyed on query.

## Multiple instances and caching
Default `use cache`/ISR storage is per-instance memory/disk: with >1 instance you get inconsistent invalidation. Configure a shared cache handler (`cacheHandlers` for `use cache`; `cacheHandler` + `cacheMaxMemorySize: 0` for legacy ISR/data cache) backed by Redis, and coordinate tag invalidation (see Distributed Tag Coordination in the docs). Sticky sessions are not required if sessions are in DB/Redis. Rolling deploys: keep old static assets available for in-flight clients (CDN retains, or `assetPrefix` to bucket with versioned paths).

## Graceful shutdown and health
`next start`/`server.js` handles SIGTERM by closing the server; set platform grace period (e.g. 30 s) and `preStop` sleep to drain load balancer. Health: `/api/health` (liveness), `/api/ready` (DB/cache, with timeouts). Set resource requests/limits; `NODE_OPTIONS=--max-old-space-size=<75% of memory limit>`. One process per container; scale horizontally.

## CI/CD
```
lint -> tsc -> unit -> next build -> docker build (cache mounts) -> scan image (Trivy/Grype) -> push (tag = git sha) -> deploy preview -> smoke test -> promote
```
Run DB migrations as a separate, backward-compatible step before the new version (expand/contract), not at app start with many replicas. Use build cache (`.next/cache` mount) to accelerate builds. Pin Node version in `.nvmrc`/`engines`/Dockerfile consistently.

## Vercel specifics (brief)
Environment variables per environment (Production/Preview/Development), "sensitive" flag for secrets, Deployment Protection for previews, regions near DB, Fluid/Node runtime defaults, function duration limits per plan (verify), Cron via `vercel.json`, Image Optimization and cache billed: restrict `remotePatterns`, set `minimumCacheTTL`. Use Observability/Speed Insights or your own OTel.

## Security at deploy time
Non-root user, read-only root FS where possible, no secrets in image layers or `NEXT_PUBLIC_*`, security headers (see headers reference), keep Next/React patched (formal security-release process since 2026-07-20), WAF/rate limiting at the edge, restrict outbound network if possible (SSRF in `next/image` remote hosts, server-side fetch of user URLs).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Container starts but unreachable | `HOSTNAME` bound to localhost | `HOSTNAME=0.0.0.0` |
| Missing CSS/JS/images in standalone | didn't copy `.next/static` / `public` | copy as in Dockerfile |
| Streaming responses arrive all at once | proxy/CDN buffering | disable buffering |
| Stale data across instances | in-memory cache per instance | shared cache handler |
| Server Action 403 behind proxy | host/origin mismatch | forward headers; `allowedOrigins` |
| Public env var wrong in prod | baked at build | build per env or runtime config |
| Old clients 404 on assets after deploy | previous static files removed | keep prior assets/CDN retention |
| OOM kills | heap limit above container limit | tune `--max-old-space-size` |

## Checklist
- [ ] Target supports required features (Cache Components, proxy, handlers)
- [ ] Standalone image non-root, health check, pinned base, no secrets baked
- [ ] Proxy/CDN: unbuffered streaming, forwarded headers, immutable static caching
- [ ] Shared cache handler for multi-instance; migrations decoupled
- [ ] Graceful shutdown and resource limits set; image scanned in CI
