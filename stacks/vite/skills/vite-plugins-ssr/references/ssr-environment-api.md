# Vite SSR, middleware mode and the Environment API
Read when: adding server-side rendering to a Vite app, building a custom SSR server, prerendering/SSG, or configuring multiple build environments (client/ssr/edge).
Targets: Vite 8.x. SSR APIs have changed across majors and the **Environment API is still stabilising**: confirm details at vite.dev/guide/ssr and vite.dev/guide/api-environment. For production apps prefer a framework (React Router framework mode, TanStack Start, SvelteKit, Nuxt, Astro, Solid Start, Next.js is separate) that handles this for you.

## When to hand-roll SSR
| Situation | Choose |
|---|---|
| Content/public app needing SEO | framework with SSR/SSG |
| Existing SPA needing a few prerendered pages | prerender plugin or script (below) |
| Custom runtime (Workers, Bun, Deno) | framework adapter or Environment API runner |
| Learning/very custom needs | custom SSR server (this reference) |

## Project shape
```
index.html              # template with <!--ssr-outlet--> placeholder
src/entry-client.tsx    # hydrateRoot(...)
src/entry-server.tsx    # export async function render(url) { return { html, head } }
server.js               # dev (Vite middleware mode) + prod (static + render)
```
Build scripts: `vite build --outDir dist/client` and `vite build --ssr src/entry-server.tsx --outDir dist/server`.

## Dev server in middleware mode (Express sketch)
```js
import express from "express";
import { createServer as createViteServer } from "vite";
const app = express();
const vite = await createViteServer({ server: { middlewareMode: true }, appType: "custom" });
app.use(vite.middlewares);
app.use("*all", async (req, res, next) => {                     // Express 5 wildcard syntax
  try {
    let template = await vite.transformIndexHtml(req.originalUrl, await fs.readFile("index.html", "utf8"));
    const { render } = await vite.ssrLoadModule("/src/entry-server.tsx");   // or the Environment API runner (verify current API name)
    const { html, head } = await render(req.originalUrl);
    res.status(200).set({ "Content-Type": "text/html" }).end(template.replace("<!--ssr-head-->", head).replace("<!--ssr-outlet-->", html));
  } catch (e) { vite.ssrFixStacktrace(e); next(e); }
});
app.listen(5173);
```
`ssrLoadModule` is the long-standing API; Vite 6+ introduced the Environment API with module runners (`environments.ssr` + `createServerModuleRunner`): check which your Vite 8 docs recommend (verify) before choosing.

## Production server
```js
app.use((await import("compression")).default());
app.use("/assets", express.static("dist/client/assets", { immutable: true, maxAge: "1y", index: false }));
const template = await fs.readFile("dist/client/index.html", "utf8");
const { render } = await import("./dist/server/entry-server.js");
app.use("*all", async (req, res) => { /* same as dev but with the prebuilt template and render */ });
```
Use `build.ssrManifest`/`manifest` (`build.manifest: true`) to emit preload links for the chunks used by the rendered route (verify flag names in current docs). Stream HTML with `renderToPipeableStream` (React) and flush the head early.

## SSR-aware code
| Concern | Rule |
|---|---|
| Browser globals | guard with `import.meta.env.SSR` / `typeof window`; avoid at module top level |
| Data fetching | in route loaders/entry-server before render, pass initial state serialized safely (`JSON.stringify(...).replace(/</g,"\\u003c")`) |
| Unique ids | `useId`/stable ids; no random at render |
| CSS | collect from the module graph in dev; emitted `.css` in prod linked via manifest |
| `import.meta.env.SSR` | tree-shakes client/server branches |
| Externals | `ssr.noExternal` for packages that must be bundled (ESM-only/needs transform), `ssr.external` for Node-native deps; `ssr.target: "node" | "webworker"` |
Cross-request state leaks: don't keep per-user data in module scope on the server; create app/store/query client per request.

## Prerendering (SSG)
```js
// scripts/prerender.js
const template = await fs.readFile("dist/client/index.html", "utf8");
const { render } = await import("../dist/server/entry-server.js");
for (const url of ["/", "/about", ...await dynamicRoutes()]) {
  const { html } = await render(url);
  const file = `dist/client${url === "/" ? "/index" : url}.html`;
  await fs.mkdir(path.dirname(file), { recursive: true });
  await fs.writeFile(file, template.replace("<!--ssr-outlet-->", html));
}
```
Serve prerendered files first with SPA fallback for the rest. Rerun on content change; sitemap generated from the same route list.

## Environment API (multi-environment builds)
Vite 6+ models `client`, `ssr` and custom environments (e.g. `edge`, `workerd`) each with their own resolve conditions, externals and plugins; frameworks use it to build for non-Node runtimes (`environments: { ssr: { build: { outDir: "dist/server" }, resolve: { conditions: [...] } } }`). In Vite 8 the API is still being stabilised (per the announcement's "looking ahead"): use it via your framework unless you maintain one. React Router v8 framework mode relies on it (`isSsrBuild` options moved to `environments.ssr.build.*`).

## Security and performance
Escape/serialize state safely; set security headers (CSP nonce for inline state script); limit request body; cache rendered HTML where safe (`stale-while-revalidate`); render timeouts; stream; memory per request; avoid synchronous heavy rendering on the event loop (use workers/caching); keep Vite out of production (dev server never in prod); externalize server deps for faster cold starts.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `window is not defined` | browser code at module top level | guard / dynamic import in effects |
| Hydration mismatch | different data/time/locale on server vs client | serialize initial state; deterministic render |
| FOUC in dev SSR | CSS not injected into SSR HTML | collect module-graph CSS (frameworks do) |
| `Cannot use import statement outside a module` | externalized ESM dep | add to `ssr.noExternal` |
| Memory leak/cross-user data | module-level state | per-request instances |
| Prod HTML references missing assets | wrong `base` or manifest | align `base`, use manifest for preloads |
| Dev server used in prod | convenience | build + node server |

## Checklist
- [ ] Framework considered first; custom SSR justified
- [ ] Separate client/server builds; per-request app state; SSR-guarded browser code
- [ ] Initial state serialized safely; manifest-driven preloads
- [ ] `ssr.noExternal/external` tuned; production server serves built output only
- [ ] Environment API usage verified against current docs
