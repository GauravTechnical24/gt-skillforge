# Crawling, indexing, sitemaps and JS rendering
Read when: pages aren't indexed, planning URL structure/redirects/sitemaps/robots, deciding SSR vs CSR for SEO, or migrating a site.
Targets: Google Search Central behaviour; other engines similar but verify. Check Search Console for ground truth.

## Control matrix
| Goal | Tool | Notes |
|---|---|---|
| Don't crawl (save budget) | `robots.txt` Disallow | does NOT remove from index if linked; blocked pages can't show noindex |
| Don't index | `<meta name="robots" content="noindex">` or `X-Robots-Tag: noindex` | page must be crawlable to see it |
| Remove entirely | 404/410 or auth | 410 is faster to drop |
| Consolidate duplicates | 301 + canonical | |
| Private/staging | HTTP auth/IP allowlist | robots.txt is not security |
```
# robots.txt
User-agent: *
Disallow: /cart
Disallow: /search?
Sitemap: https://www.example.com/sitemap.xml
```
Never `Disallow: /` in production; add a deploy check that fetches `/robots.txt` and fails if it contains it (and the inverse on staging).

## Sitemaps
- XML, UTF-8, <= 50,000 URLs and <= 50 MB uncompressed per file; sitemap index for more.
- Only canonical, 200, indexable URLs; accurate `<lastmod>` (real content change only; Google ignores `priority`/`changefreq`).
- Generate from the same data source as pages (framework route: Next `app/sitemap.ts`, Astro/Nuxt plugins, build script).
- Submit in Search Console; reference in robots.txt.

## Status codes and redirects
| Case | Code |
|---|---|
| OK | 200 |
| Moved permanently | 301/308 |
| Temporary | 302/307 |
| Gone | 410 |
| Not found | 404 (real status, not "soft 404" 200 page) |
| Server down/maintenance | 503 + `Retry-After` |
Avoid redirect chains (max 1 hop), redirect loops, and JS-only redirects. Keep old URL map for migrations; test top-traffic URLs before launch; keep redirects >= 1 year.

## URL design
Lowercase, hyphens, stable, human-readable, no session ids; fewer parameters; one trailing-slash policy; keep depth reasonable; don't change URLs without redirects. Faceted navigation: only indexable combinations get crawlable links, others `noindex` or fragment/`rel="nofollow"` internal links (verify guidance), and a parameter canonical.

## Internal linking
Real `<a href>` links (Googlebot doesn't click buttons or follow `onclick`); descriptive anchor text; breadcrumbs; every important page within ~3 clicks of home; no orphan pages (compare sitemap vs crawl). Use `rel="nofollow ugc"` / `sponsored` for user/paid links.

## Rendering strategies
| Strategy | SEO | Use when |
|---|---|---|
| Static/SSG | best | content sites, docs, marketing |
| SSR/streaming | good | dynamic, per-request content |
| ISR / cached SSR | good | large catalogs |
| CSR-only SPA | risky: delayed render, social bots blind | internal apps behind login only |
Content that must rank (text, links, metadata, structured data) should be in the initial HTML. Don't lazy-load primary content on scroll without a crawlable alternative; paginate with links instead of infinite scroll only. Dynamic rendering (serving bots different HTML) is a deprecated workaround.
Test: "View source" + Search Console URL Inspection "Live test" -> rendered HTML & screenshot.

## International
Subdirectories or ccTLDs with hreflang; don't auto-redirect by IP/Accept-Language without a way to switch (bots crawl from US); keep `lang` correct.

## Migration checklist
1. Crawl old site (Screaming Frog/`wget --spider`), export URLs + traffic from Search Console.
2. Map 1:1 redirects; preserve titles/headings/content where rankings exist.
3. Staging test: status codes, canonicals, robots, sitemap, hreflang.
4. Launch: submit new sitemap, use Change of Address (domain moves), monitor Coverage/Pages report, 404s, CWV, impressions for 4-8 weeks.

## Monitoring
Search Console: Pages (indexing) report, Crawl stats, CWV; server logs for Googlebot (verify by reverse DNS); alerts on sudden `noindex`, 5xx rate, sitemap errors; Lighthouse CI SEO audits for basics (not a ranking proof).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| "Crawled - not indexed" | thin/duplicate content, weak internal links | improve content, consolidate, link in |
| "Discovered - not indexed" | low crawl demand/budget | internal links, sitemap, quality |
| "Indexed, though blocked by robots.txt" | disallow + external links | allow crawl + noindex, or remove links |
| Noindex shipped to prod | env flag from staging | deploy check; env-based robots test |
| Soft 404 | empty page with 200 | return 404/410 |
| Duplicate www/non-www | missing redirect | single canonical host with 301 |

## Checklist
- [ ] robots.txt, sitemap, canonical, status codes verified in prod
- [ ] Primary content/links/metadata in server HTML
- [ ] Redirect map tested; no chains
- [ ] Search Console connected, alerts on indexing drops
