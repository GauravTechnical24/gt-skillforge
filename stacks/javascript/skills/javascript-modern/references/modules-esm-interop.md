# ES modules, CommonJS interop, dynamic import and module design
Read when: converting CJS to ESM, fixing "require is not defined"/"ERR_REQUIRE_ESM", designing exports, using import maps/dynamic import/top-level await, or avoiding circular imports.
Targets: Node 22/24/26 (`require(esm)` works without flag in these lines: verify exact behaviour for your version), evergreen browsers.

## Rules
| Rule | Why |
|---|---|
| `"type": "module"` in package.json for app code | `.js` is ESM; use `.cjs` for rare CJS files |
| Include extensions in relative imports (`./util.js`) in Node/browser | no extension guessing in ESM |
| `node:` prefix for built-ins (`node:fs/promises`) | clear, no shadowing |
| Named exports over default exports | refactor-safe, better tree-shaking and autocomplete |
| One public surface per folder via `index.js` only when intentional | barrel files hurt tree-shaking and cycles |
| No side effects at import time (except entry points) | testability, tree-shaking; mark `"sideEffects": false` for libraries if true |
| Top-level `await` only in entry/config modules | blocks importers |

## ESM equivalents of CJS globals
```js
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);          // or import.meta.dirname / import.meta.filename (Node 20.11+)
const cfg = JSON.parse(await readFile(new URL("./cfg.json", import.meta.url), "utf8"));
import data from "./data.json" with { type: "json" };     // import attributes (not `assert`)
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);           // load CJS/native addons when needed
```

## Interop matrix
| From -> To | Works? | How |
|---|---|---|
| ESM imports CJS | yes | `import pkg from "cjs-pkg"` (default = `module.exports`); named exports only if statically detectable |
| CJS requires ESM | modern Node: yes for sync (no top-level await) ESM via `require()`; older: `await import()` | verify on your Node version |
| Browser imports npm package | needs bundler or import map | Vite/esbuild, or `<script type="importmap">` |
| TS `import x from` CJS | needs `esModuleInterop`/`module: nodenext` semantic match | follow bundler/Node resolution rule |

Library authors: ship ESM (and optionally CJS) with `exports` map:
```json
{ "type": "module",
  "exports": { ".": { "types": "./dist/index.d.ts", "import": "./dist/index.js", "require": "./dist/index.cjs" }, "./package.json": "./package.json" },
  "files": ["dist"], "sideEffects": false }
```
Put `types` first; don't publish both formats if consumers could load both (dual package hazard: two instances of module state).

## Dynamic import and code splitting
```js
const { render } = await import("./chart.js");             // lazy, returns namespace
button.addEventListener("click", async () => (await import("./editor.js")).open(), { once: true });
const mod = await import(`./locales/${lang}.js`);           // bundlers need static prefix + extension
```
Validate the dynamic part against an allowlist (never import user-controlled paths). Handle load failure (`catch` -> retry/reload) because chunks can 404 after deploys.

## Import maps (no-build browser apps)
```html
<script type="importmap">{ "imports": { "lit": "/vendor/lit-3.js", "app/": "/src/" } }</script>
<script type="module" src="/src/main.js"></script>
```
Pin and self-host URLs; add SRI via `integrity` in the import map (verify support) or serve with strong cache headers.

## Cycles and structure
- Break cycles by moving shared code down into a leaf module; use dependency direction rules (`ui -> domain -> utils`); detect with `madge --circular` or ESLint `import/no-cycle`.
- Live bindings: imported names reflect later reassignments by the exporter; mutate via exported functions, not by assigning imports (read-only).
- Avoid `export *` chains in libraries; avoid default + named mix.

## Packaging checks
`npm pack --dry-run` shows what ships; `npx publint` and `npx @arethetypeswrong/cli --pack` validate `exports`/types for ESM+CJS consumers; test by importing from a temp project in both modes.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `ERR_MODULE_NOT_FOUND` for `./util` | missing extension | `./util.js` |
| `__dirname is not defined` | ESM | `import.meta.dirname` / `fileURLToPath` |
| `ERR_REQUIRE_ESM` / "require() of ES Module" | old Node or top-level await in target | `await import()` or upgrade/convert |
| Named import from CJS fails | not statically analyzable | default import then destructure |
| Two copies of a singleton | dual package hazard | ESM-only or wrapper re-export |
| JSON import error | missing attribute | `with { type: "json" }` |
| Bundle includes whole library | barrel/`sideEffects` unset | deep imports, `sideEffects` flag |

## Checklist
- [ ] `type: module`, extensions in relative imports, `node:` built-ins
- [ ] Named exports, no import-time side effects, no cycles
- [ ] Library `exports` map validated with publint/attw
- [ ] Dynamic import paths allowlisted; chunk-load errors handled
