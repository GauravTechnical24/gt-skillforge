# Caching, compression and delivery
Read when: configuring Cache-Control, CDN, compression, HTTP versions, service workers, or diagnosing stale/uncacheable assets.
Targets: HTTP caching per RFC 9111; examples in nginx and Node/Express. Header names are standard; CDN-specific features: verify with your provider.

## Cache policy table
| Resource | Header | Notes |
|---|---|---|
| Hashed assets (`app.3f9a1c.js`, fonts, images with content hash) | `Cache-Control: public, max-age=31536000, immutable` | filename changes on content change |
| HTML documents | `Cache-Control: no-cache` (revalidate with ETag) or short `s-maxage` + `stale-while-revalidate` at CDN | never long max-age on unhashed HTML |
| API JSON (public) | `max-age=60, stale-while-revalidate=300` | choose per freshness need |
| API JSON (private) | `private, no-store` | user data: never shared caches |
| Auth/sensitive pages | `no-store` | also breaks bfcache; use sparingly |
| Unhashed static (favicon, robots) | `max-age=3600` + ETag | |
`no-cache` means "revalidate", `no-store` means "do not store". `Vary: Accept-Encoding` (and `Accept` if content negotiating images); keep `Vary` minimal or cache hit ratio collapses.

## nginx sketch
```nginx
gzip off; brotli on; brotli_types text/css application/javascript application/json image/svg+xml;
location /assets/ { add_header Cache-Control "public, max-age=31536000, immutable"; try_files $uri =404; }
location / { add_header Cache-Control "no-cache"; try_files $uri /index.html; }   # SPA fallback
add_header X-Content-Type-Options nosniff always;
```
Express: `app.use("/assets", express.static("dist/assets", { immutable: true, maxAge: "1y" }))`, and HTML with `setHeaders` to `no-cache`.

## Compression
Brotli (q 5-6 dynamic, 11 precompressed at build) for text; gzip fallback; no compression for already-compressed media (jpg, avif, woff2 is already compressed). Precompress static assets (`.br`, `.gz`) and serve via `Content-Encoding` negotiation.

## Protocols and network
HTTP/2 or HTTP/3 (QUIC) at the CDN; keep connections warm (`preconnect`); TLS 1.3; avoid domain sharding; avoid redirect chains (`http -> https -> www` collapse into one); enable HSTS only after HTTPS is solid.

## CDN
- Cache HTML at the edge only if personalization is separated (edge includes / client fetch).
- Purge by surrogate key/tag on content change; use `stale-while-revalidate` and `stale-if-error`.
- Normalize query strings and cookies in the cache key; strip tracking params.
- Put images behind an image-resizing CDN; set `Accept` vary rules once.
- Compress and cache API responses where public.

## ETag / conditional requests
Strong ETag from content hash; support `If-None-Match` -> `304`. For streamed HTML, weak ETags are fine. Don't send both `Expires` and `max-age` with conflicting values.

## Service workers (only with a maintenance plan)
| Strategy | For |
|---|---|
| Cache-first (versioned precache) | app shell, hashed assets |
| Network-first with timeout | HTML, API reads |
| Stale-while-revalidate | avatars, non-critical data |
Use Workbox or a framework plugin; version caches; implement update UX ("New version, reload"); provide an emergency kill switch (serve a self-unregistering `sw.js`, `no-cache` on `sw.js` itself); never cache POST or auth responses.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Users stuck on old JS | HTML cached long, or chunk 404 after deploy | `no-cache` HTML; keep previous build assets for a while; handle chunk-load error with reload |
| 100% CDN misses | `Vary: Cookie`/`User-Agent` or query noise | normalise cache key |
| Fonts re-downloaded | `no-cache` on font path | immutable + hashed |
| Private data cached publicly | missing `private`/`no-store` | audit with `curl -I` through CDN |
| Back button slow | `no-store` on HTML | allow bfcache where safe |

## Verify
```bash
curl -sI -H "Accept-Encoding: br" https://example.com/assets/app.3f9a1c.js | grep -iE "cache-control|content-encoding|etag|age|vary"
```
Look for `age` (CDN hit), `content-encoding: br`, immutable on hashed files.

## Checklist
- [ ] Hashed assets immutable 1y; HTML revalidated
- [ ] Brotli on, redirects collapsed, HTTP/2+ on
- [ ] No sensitive response cacheable by shared caches
- [ ] Deploy keeps old assets available or reload-on-chunk-error exists
- [ ] Service worker (if any) has versioning and kill switch
