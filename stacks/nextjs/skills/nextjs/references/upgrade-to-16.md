# Upgrading to Next.js 16 (from 14/15)
Read when: migrating an existing app to Next.js 16.x, planning the sequence, or fixing breaking-change errors after the upgrade.
Targets: Next.js 16.x (16.5 on 2026-12-02). Authoritative guide: nextjs.org/docs/app/guides/upgrading/version-16. Items marked (verify) were not confirmed against that page.

## Plan
1. Be on the latest 15.x and fix deprecation warnings (async request APIs, `next/image` changes).
2. Clean git tree; run the codemod/agent upgrade: `npx @next/codemod@canary upgrade latest` (or `npx next upgrade`/`--agent` helpers where available: verify command in the guide).
3. Update React/React DOM to 19.2, types (`@types/react`, `@types/react-dom`), `eslint-config-next`.
4. Fix build errors; run tests; compare route table and bundle sizes; deploy to preview.
5. Optionally adopt Cache Components and the React Compiler as **separate** follow-up PRs.

## Breaking or notable changes (summary)
| Area | Change | Action |
|---|---|---|
| Node/TS | min Node 20.9, TypeScript 5.1+ (verify) | use Node 24/26 LTS |
| Bundler | Turbopack default for `dev` and `build` | custom `webpack` config: migrate loaders or opt out with `--webpack` (verify) |
| Request APIs | `params`, `searchParams`, `cookies()`, `headers()`, `draftMode()` async only | `await`; codemod `next-async-request-api` |
| `middleware.ts` | deprecated -> `proxy.ts` (`proxy` function, Node runtime) | rename; codemod/message page |
| Caching | `experimental.ppr`/`dynamicIO` replaced by `cacheComponents`; `"use cache"` stable | see migration below |
| Caching APIs | `revalidateTag(tag, profile)` two-arg form; `updateTag` (actions); `refresh` (verify); `cacheLife`/`cacheTag` stable (no `unstable_` prefix) | update imports/calls |
| Route segment config | `dynamic`, `revalidate`, `fetchCache`, `experimental_ppr`, `runtime = "edge"` removed/unsupported with Cache Components | delete or replace with `use cache` + `cacheLife`; use Node runtime |
| `next/image` | `images.domains` deprecated -> `remotePatterns`; default quality/sizes/caching defaults changed; local images with query strings need `images.localPatterns` (verify) | adjust config |
| `next lint` | removed (verify) | run ESLint/Biome directly; flat config |
| AMP, `serverRuntimeConfig`/`publicRuntimeConfig` | removed (verify) | env vars |
| Parallel routes | `default.tsx` required for every slot | add files |
| Layout/prefetch | rewritten routing/prefetch (layout deduplication, incremental prefetch) | check custom prefetch hacks |
| React Compiler | `reactCompiler` option stable but opt-in | install `babel-plugin-react-compiler` |
| Dev/build outputs | separate dirs for dev/build (verify) | adjust CI cache paths |

## Cache Components migration (opt-in)
1. `next.config.ts`: `cacheComponents: true`; delete `experimental.ppr`/`dynamicIO`.
2. Run `next build`: each "blocking route" error points at runtime data or uncached IO outside `Suspense`. For each:
   - shared/stable data -> move into a `"use cache"` function with explicit `cacheLife` and `cacheTag`;
   - per-request data (`cookies`, `headers`, `searchParams`) -> read inside a component wrapped in `Suspense`, pass values (not promises) into cached functions;
   - truly static -> `cacheLife("max")`.
3. Remove `export const dynamic/revalidate/fetchCache`: `force-dynamic` is unnecessary; `force-static` -> `"use cache"` + `cacheLife("max")`; `revalidate = N` -> `cacheLife` profile.
4. Replace `unstable_cache` with `"use cache"`; `revalidateTag(tag)` -> `revalidateTag(tag, "max")` (or `updateTag` in actions).
5. Replace `export const runtime = "edge"` with Node runtime (or proxy for edge-like logic).
6. Verify behaviour with `next build && next start` (dev hides cache behaviour).

## `fetch` caching changes (from 14 -> 15 -> 16)
`fetch` is not cached by default (since 15); in 16 cache semantics are explicit via `"use cache"`; `fetch(url, { next: { tags } })` still tags data (verify interplay with Cache Components). GET Route Handlers are not cached by default.

## Codemods worth running
| Codemod | Purpose |
|---|---|
| `upgrade` | bumps packages and applies applicable transforms |
| `next-async-request-api` | adds `await` to request APIs/params |
| `middleware-to-proxy` (verify name) | rename + function export |
| `remove-unstable-prefix` | `unstable_cacheLife` -> `cacheLife` etc. |
| `remove-experimental-ppr` | clean segment configs |
Run on a branch, review the diff by hand: codemods leave `// TODO` comments for patterns they can't convert.

## Verification checklist after upgrade
```bash
npm run lint && npx tsc --noEmit && npm test && npm run build && npm run start
```
Check: route table symbols (static/prerendered/dynamic), images load, auth flows (cookies), forms/actions revalidate, metadata, sitemap/robots, env vars, Docker image runs, ISR/cache behaviour behind your CDN, error pages, observability still reporting.

## Patch hygiene
Next.js has a formal security release process (since 2026-07-20): subscribe to advisories, keep the latest patch of your minor, pin exact versions in the lockfile, redeploy after RSC/React advisories.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| Build error about `params` | sync usage left | `await params`; run codemod |
| "Route ... used `cookies()` outside Suspense" | Cache Components on | wrap consumer in `Suspense` |
| Webpack config ignored/fails | Turbopack default | port config or `--webpack` temporarily |
| Images 400 after upgrade | `domains` removed/localPatterns | `remotePatterns`/`localPatterns` |
| Dev feels different from prod | caching only in prod | test with `next start` |
| CI cache misses | new output dirs | update cache paths |
| Middleware not running | file renamed but still exporting `middleware` | export `proxy` |

## Checklist
- [ ] On latest 15.x warnings-free before jumping
- [ ] Async request APIs, `proxy.ts`, image config, lint command updated
- [ ] Segment configs removed if Cache Components enabled
- [ ] Production-mode verification and preview deploy
- [ ] Latest patch pinned; advisories monitored
