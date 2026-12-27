# Head metadata, social cards and structured data
Read when: writing or auditing `<head>` tags, Open Graph/Twitter cards, canonical URLs, hreflang, or JSON-LD.
Targets: Google Search documentation, Open Graph protocol, schema.org. Rich-result eligibility changes often: verify in Google's structured data docs and Rich Results Test.

## Minimum head per page
```html
<title>Order tracking | Acme</title>                       <!-- unique, ~50-60 chars, primary keyword first -->
<meta name="description" content="Track your Acme order in real time…">   <!-- unique, ~120-160 chars; a snippet candidate, not a ranking factor -->
<link rel="canonical" href="https://www.example.com/orders/track">          <!-- absolute, one per page, self-referencing by default -->
<meta name="robots" content="index,follow">                  <!-- omit when default; use noindex for thin/private pages -->
<link rel="icon" href="/favicon.ico" sizes="32x32"><link rel="icon" href="/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
```
Titles/descriptions are written per page template from data; never leave "Home" or framework defaults.

## Open Graph and Twitter/X
```html
<meta property="og:type" content="website">
<meta property="og:site_name" content="Acme">
<meta property="og:title" content="Order tracking">
<meta property="og:description" content="…">
<meta property="og:url" content="https://www.example.com/orders/track">
<meta property="og:image" content="https://www.example.com/og/track.png">   <!-- absolute URL, 1200x630, < 5 MB, text legible small -->
<meta property="og:image:alt" content="…">
<meta name="twitter:card" content="summary_large_image">
```
Social crawlers do not run JS: tags must be in the server-rendered HTML. Cache busting: change image URL; re-scrape with platform debuggers.

## Canonicals and duplicates
| Case | Do |
|---|---|
| `?utm_*`, sort/filter params | canonical to clean URL |
| http/https, www/non-www, trailing slash | 301 to one form + canonical |
| Paginated lists | self-canonical per page; link pages with real `<a href>`; don't canonicalize page 2 to page 1 |
| Syndicated content | cross-domain canonical to the original |
| Staging/preview | `noindex` + auth; never rely on robots.txt alone |
Canonical is a hint; keep internal links, sitemap and redirects consistent with it.

## hreflang
```html
<link rel="alternate" hreflang="en" href="https://example.com/en/">
<link rel="alternate" hreflang="de" href="https://example.com/de/">
<link rel="alternate" hreflang="x-default" href="https://example.com/">
```
Reciprocal (every version lists all versions, including itself), absolute URLs, valid ISO codes; can alternatively live in the sitemap.

## JSON-LD
```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "How to track an order",
  "datePublished": "2026-03-01T08:00:00+00:00",
  "dateModified": "2026-06-10T09:30:00+00:00",
  "author": [{ "@type": "Person", "name": "A. Writer", "url": "https://example.com/authors/a-writer" }],
  "image": ["https://example.com/img/track-1200.jpg"],
  "publisher": { "@type": "Organization", "name": "Acme", "logo": { "@type": "ImageObject", "url": "https://example.com/logo.png" } }
}
</script>
```
| Page | Types |
|---|---|
| Site | `Organization` (+`WebSite` with `SearchAction` optional) |
| Article/blog | `Article`/`BlogPosting` |
| Product | `Product` + `Offer` (price, currency, availability) + `AggregateRating` only if real reviews shown on page |
| Navigation | `BreadcrumbList` |
| Local business | `LocalBusiness` |
| Video | `VideoObject` |
Rules: markup must describe content visible on the page; no fake reviews/ratings; one source of truth (generate from the same data as the UI); escape `<` as `\u003c` when serializing user data into JSON-LD; validate with Rich Results Test and Schema Markup Validator. FAQ/HowTo rich results are restricted or retired in Google Search (verify current status) but the markup is harmless when accurate.

## Web app manifest
`name`, `short_name`, `start_url`, `display`, `icons` (192/512 + maskable), `theme_color`, `background_color`. Needed only for installable apps/PWA.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Social card shows no image | relative URL / client-rendered tags / blocked bot | absolute URL in SSR head |
| Google picks other canonical | conflicting signals (sitemap, links, redirects) | align all signals |
| Rich result lost | markup doesn't match visible content | fix data or remove markup |
| Same title everywhere | template default | per-route metadata function |
| Titles rewritten in SERP | too long/keyword stuffed/boilerplate | concise, descriptive |

## Checklist
- [ ] Unique title + description + canonical per indexable page
- [ ] OG image 1200x630 absolute, in server HTML
- [ ] hreflang reciprocal (if multilingual)
- [ ] JSON-LD validated, matches visible content
- [ ] Non-prod environments noindex + auth
