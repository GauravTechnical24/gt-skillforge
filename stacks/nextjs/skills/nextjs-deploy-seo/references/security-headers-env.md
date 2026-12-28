# Next.js security headers, environment variables and hardening
Read when: configuring headers/CSP, handling env vars and secrets, locking down images/redirects/SSRF, or running a security review of a Next.js app.
Targets: Next.js 16.x. Header values are starting points: test against your third-party scripts. Keep Next/React on the latest patch (formal security-release process since 2026-07-20; RSC advisories 2025-2026).

## Headers via `next.config.ts`
```ts
const securityHeaders = [
  { key: "Strict-Transport-Security", value: "max-age=63072000; includeSubDomains; preload" },   // only when HTTPS everywhere
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
  { key: "X-Frame-Options", value: "DENY" },                                   // plus CSP frame-ancestors
  { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=(), interest-cohort=()" },
  { key: "Cross-Origin-Opener-Policy", value: "same-origin" },
];
const config: NextConfig = {
  poweredByHeader: false,
  async headers() { return [{ source: "/:path*", headers: securityHeaders }]; },
};
```
Test with securityheaders.com / `curl -I`. Don't enable HSTS preload until sure.

## Content-Security-Policy
| Approach | Pros/cons |
|---|---|
| Static CSP in `headers()` with `'self'` + hashes | keeps pages static/cacheable; inline scripts need hashes; Next injects inline scripts so `'unsafe-inline'` is often needed without nonces |
| Nonce-based via `proxy.ts` (`'strict-dynamic'`) | strongest; all pages dynamic (no static HTML cache), set `x-nonce` and read with `headers()`; Next applies the nonce to its own scripts when it finds it in the CSP header |
| Report-only first | `Content-Security-Policy-Report-Only` + `report-to`/`report-uri` to collect violations |
Baseline directives: `default-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'; img-src 'self' data: blob: https://cdn.example.com; connect-src 'self' <api origins>; upgrade-insecure-requests`. Add Trusted Types (`require-trusted-types-for 'script'`) when feasible. See the proxy reference for a nonce example.

## Environment variables
| Prefix/location | Visibility |
|---|---|
| `NEXT_PUBLIC_*` | inlined into client JS at build: **public**, never secrets |
| other `process.env.*` | server only (Server Components, actions, handlers, proxy) |
| `.env`, `.env.local`, `.env.production` | loaded by Next (`.env*.local` ignored by git); production secrets come from the platform/secret manager, not files |
```ts
// server/env.ts
import "server-only";
import { z } from "zod";
const Server = z.object({ DATABASE_URL: z.url(), SESSION_SECRET: z.string().min(32), STRIPE_WEBHOOK_SECRET: z.string().min(10) });
export const env = Server.parse(process.env);          // fails at first import (boot/build); log names of missing vars, never values
// public values in a separate module validated from NEXT_PUBLIC_* only
```
Rules: `.env.example` with placeholders committed; real `.env*` ignored; rotate secrets on leak; separate values per environment; CI secrets scoped to jobs; secret scanning (gitleaks/GitHub push protection); never expose server env via props to client components or `generateStaticParams` output.

## Server-side request forgery and open redirects
- `next/image`: strict `remotePatterns`; don't proxy arbitrary URLs.
- Server `fetch` of user-supplied URLs: allowlist hosts, block private IP ranges (169.254.0.0/16, 10/8, 172.16/12, 192.168/16, localhost, metadata endpoints), disable redirects or revalidate, timeouts, response size caps.
- Redirect targets (`next` param): accept only relative paths starting with `/` and not `//` or `/\`.
- Webhooks: verify signatures; IP allowlists as secondary.

## XSS and injection
React escapes by default: dangers are `dangerouslySetInnerHTML` (sanitize with DOMPurify server/client or render markdown with a safe pipeline), `href`/`src` with `javascript:` URLs (validate protocols), JSON-LD (escape `<`), and server-side HTML in Route Handlers (`Content-Type`). SQL: parameterized queries/ORM only; no string-built queries. Command execution: avoid `child_process` with user input.

## CSRF and cookies
Server Actions compare `Origin` with `Host`/`X-Forwarded-Host` (set `serverActions.allowedOrigins` for multi-domain/proxy setups); custom POST handlers need Origin checks or tokens; cookies `SameSite=Lax`/`Strict`, `httpOnly`, `Secure`, `__Host-` prefix.

## Rate limiting and abuse
Auth routes, signup, password reset, contact forms, expensive actions: per-IP and per-user limits using Redis/KV (or WAF/CDN rules); CAPTCHA after thresholds; request body size limits (`serverActions.bodySizeLimit`, handler checks); timeouts on upstream calls; bot protection at the edge.

## Dependency and build supply chain
`npm ci`, lockfile committed, `npm audit --omit=dev` in CI, Renovate/Dependabot, review new packages and install scripts, pin GitHub Actions by SHA, build in clean CI (not laptops), SBOM/image scanning, provenance on images (optional). Avoid unvetted client SDKs that require broad CSP relaxations.

## Information exposure
Production errors show generic messages (use `digest`); no stack traces in responses; disable source map serving (`productionBrowserSourceMaps: false` unless uploaded privately); remove `X-Powered-By`; don't leak internal hostnames in HTML/RSC payload; avoid passing whole DB rows as props (RSC payload is visible in the page).

## Security review checklist (quick audit)
1. Every Server Action/Route Handler: authn, authz (resource-level), schema validation. 2. DAL scoped by user/tenant. 3. No secrets under `NEXT_PUBLIC_`. 4. Headers + CSP present. 5. Image/redirect/SSRF allowlists. 6. Rate limits on auth/mutations. 7. Patched Next/React. 8. Logs free of secrets/PII. 9. CORS minimal. 10. Backups/secrets rotation documented.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| CSP blocks Next inline scripts | strict CSP without nonce/hash | nonce via proxy or hashes; use report-only first |
| Pages no longer static after nonce CSP | nonce requires per-request render | accept dynamic or use hash/static policy |
| Secret appears in client bundle | `NEXT_PUBLIC_` or shared module import | rename; move to server-only module |
| Env missing in prod only | file-based `.env` not deployed | set in platform; validate at boot |
| HSTS locks out HTTP subdomain | `includeSubDomains` too early | stage rollout, short max-age first |
| Third-party widget broken after headers | COOP/COEP/frame rules | adjust per-route headers |

## Checklist
- [ ] Security headers set; CSP in report-only then enforced
- [ ] Env validated in a `server-only` module; no secrets in `NEXT_PUBLIC_*`
- [ ] SSRF/open-redirect/XSS sinks reviewed; Origin checks working behind proxies
- [ ] Rate limits and body limits on public endpoints
- [ ] Patch cadence + advisories subscription; audit in CI
