---
name: html-seo
description: Use for technical SEO of web pages: title/meta/canonical, Open Graph, JSON-LD, hreflang, robots.txt, sitemaps, redirects, status codes, SSR vs CSR indexing and fixing "not indexed" pages.
---

# HTML SEO

## Quick rules
- Every indexable page has a unique `<title>`, meta description, one `h1`, self-referencing absolute canonical, and `lang`.
- All SEO-relevant content (text, links, metadata, JSON-LD) is in the initial server HTML; social bots do not run JS.
- Real `<a href>` links for navigation and pagination; descriptive anchor text; no orphan pages.
- Canonical host/protocol/trailing-slash enforced with a single 301; no redirect chains; real 404/410 for missing pages (no soft 404s).
- `robots.txt` controls crawling, `noindex` controls indexing; a blocked page cannot show `noindex`. Never rely on robots.txt for privacy.
- Staging/preview: auth plus `noindex`; add a deploy check that production `robots.txt` and meta robots are not blocking.
- Sitemap: only canonical, 200, indexable URLs; real `lastmod`; <= 50,000 URLs per file; listed in robots.txt and Search Console.
- JSON-LD must match visible content; never invent ratings/reviews; validate with Rich Results Test; escape `<` in serialized data.
- Open Graph image absolute, 1200x630, `og:title`/`og:description`/`og:url`; `twitter:card`.
- hreflang is reciprocal and absolute, includes `x-default`.
- Faceted/parameter URLs: canonicalize or `noindex`; keep crawlable links only to valuable combinations.
- Core Web Vitals and mobile usability affect experience signals: see web-performance.
- Verify with Search Console URL Inspection (live test), Pages report, server logs; mark Google-specific behaviours that change as (verify).

## Triage table
| Symptom | Likely cause |
|---|---|
| "Crawled - currently not indexed" | thin or duplicate content, weak internal links |
| "Discovered - not indexed" | low crawl demand, poor linking |
| Wrong URL picked as canonical | conflicting canonical/sitemap/redirect signals |
| Social preview empty | tags client-rendered or relative image URL |
| Traffic drop after release | accidental noindex, redirects lost, blocked JS/CSS |

## References
| File | Read when |
|---|---|
| `references/metadata-structured-data.md` | writing head tags, OG cards, canonicals, hreflang, JSON-LD |
| `references/crawl-indexing-rendering.md` | robots/noindex, sitemaps, redirects, rendering strategy, migrations, indexing issues |
