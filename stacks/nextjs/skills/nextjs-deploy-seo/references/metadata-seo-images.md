# Next.js metadata, SEO, images and fonts
Read when: setting titles/descriptions/OG, sitemap/robots/manifest, JSON-LD, canonical/i18n alternates, `next/image` and `next/font` configuration, or fixing indexing problems in a Next.js site.
Targets: Next.js 16.x Metadata API (`metadata`, `generateMetadata`, metadata files). Verify image defaults changed in 16 at nextjs.org/docs/app/api-reference/components/image.

## Metadata API
```tsx
// app/layout.tsx
import type { Metadata } from "next";
export const metadata: Metadata = {
  metadataBase: new URL("https://www.example.com"),            // resolves relative URLs (canonical, OG)
  title: { default: "Acme", template: "%s | Acme" },
  description: "…",
  alternates: { canonical: "/" },
  openGraph: { type: "website", siteName: "Acme", locale: "en_US" },
  twitter: { card: "summary_large_image" },
  robots: { index: true, follow: true },
};
// app/blog/[slug]/page.tsx
export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }): Promise<Metadata> {
  const { slug } = await params;
  const post = await getPost(slug);                         // cached data function: deduped with the page's own call
  if (!post) return {};
  return { title: post.title, description: post.summary, alternates: { canonical: `/blog/${slug}` },
           openGraph: { title: post.title, description: post.summary, type: "article", publishedTime: post.publishedAt, images: [`/blog/${slug}/opengraph-image`] } };
}
```
Metadata merges from layouts to pages (page overrides). `generateMetadata` and the page share data: wrap the loader in a cached function (`"use cache"` or `React.cache`) so it runs once. With Cache Components, metadata that depends on request data streams (verify behaviour for `generateMetadata` reading runtime APIs: needs `Suspense`-compatible patterns in docs).
Metadata is for `<head>`; viewport/theme color use `export const viewport: Viewport`.

## File-based metadata
| File | Result |
|---|---|
| `app/sitemap.ts` | `/sitemap.xml`; `generateSitemaps` for > 50k URLs |
| `app/robots.ts` | `/robots.txt` (block non-prod: `process.env.VERCEL_ENV !== "production"` or your env flag) |
| `app/manifest.ts` | web app manifest |
| `opengraph-image.tsx` / `twitter-image.tsx` | dynamic social image via `ImageResponse` (`next/og`) |
| `icon.tsx`, `apple-icon.png`, `favicon.ico` | icons |
```ts
// app/sitemap.ts
import type { MetadataRoute } from "next";
export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const posts = await getAllPosts();
  return [{ url: "https://www.example.com", lastModified: new Date() }, ...posts.map((p) => ({ url: `https://www.example.com/blog/${p.slug}`, lastModified: p.updatedAt }))];
}
```
Only canonical, indexable, 200 URLs; real `lastModified`.

## SEO rules in Next
- One `h1`; semantic landmarks; real `<Link href>`; content in server-rendered HTML (Server Components): avoid client-only primary content.
- `notFound()` returns a real 404 status for missing resources; `redirect()` (307) vs `permanentRedirect()` (308); config `redirects` with `permanent: true` for migrations.
- Canonical host redirect (apex <-> www) at the CDN or `redirects` config; trailing slash policy via `trailingSlash`.
- Preview/staging: `robots: { index: false }` via env + auth; `X-Robots-Tag: noindex` header in `headers()` for non-prod.
- i18n: `alternates.languages` for hreflang; locale in path; sitemap with alternates.
- Structured data: render JSON-LD in a server component and escape `<`:
```tsx
<script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd).replace(/</g, "\\u003c") }} />
```
- Pagination/filter URLs: canonical rules; avoid indexable infinite parameter combos.
- Core Web Vitals matter for experience: see web-vitals reference.

## next/image
```tsx
import Image from "next/image";
<Image src={post.cover} alt={post.coverAlt} width={1200} height={630} sizes="(min-width: 60rem) 60rem, 100vw" priority={isLcp} />
<div className="relative aspect-video"><Image src={url} alt="" fill sizes="50vw" className="object-cover" /></div>
```
- Always `alt`; width/height or `fill` + sized parent; accurate `sizes`; `priority` (or `fetchPriority="high"`) only on the LCP image; lazy loading is default.
- Remote images: `images.remotePatterns` allowlist (protocol, hostname, pathname) not `domains` (deprecated); local images with query strings need `images.localPatterns` (verify 16 behaviour); protect the optimizer from abuse (strict patterns, `minimumCacheTTL`, `maximumResponseBody`, `qualities` allowlist: verify option names for 16).
- Formats `["image/avif", "image/webp"]`; consider an external loader/CDN at scale; `unoptimized` for SVG or when using an upstream optimizer.
- Placeholders: `placeholder="blur"` with static imports or `blurDataURL`.

## next/font
```tsx
import { Inter } from "next/font/google";
const inter = Inter({ subsets: ["latin"], display: "swap", variable: "--font-inter" });
<html lang="en" className={inter.variable}>
```
Self-hosted at build time (no runtime request to Google), automatic size-adjust fallback (low CLS); local fonts via `next/font/local`; subset and limit weights; use CSS variable with Tailwind `@theme { --font-sans: var(--font-inter) }`.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Relative OG image URLs break | no `metadataBase` | set it |
| Duplicate titles | page doesn't override template | set `title` per page |
| Wrong canonical in previews | `metadataBase` hardcoded prod | env-based base URL |
| `generateMetadata` double-fetches | uncached shared loader | cache loader |
| Image 400 "hostname not configured" | missing remotePattern | add pattern |
| LCP image slow | lazy/oversized/`sizes` missing | `priority`, correct `sizes`, AVIF |
| Indexed staging | no noindex/auth | robots + header + auth |
| JSON-LD XSS | unescaped user data | escape `<` |

## Checklist
- [ ] `metadataBase`, title template, per-page `generateMetadata`, canonical
- [ ] sitemap/robots/manifest/OG images present; non-prod noindexed
- [ ] Real 404/301/308 behaviour; hreflang if multilingual
- [ ] `next/image` sized with `sizes`, one `priority` image, strict `remotePatterns`
- [ ] `next/font` self-hosted with variables; JSON-LD escaped
