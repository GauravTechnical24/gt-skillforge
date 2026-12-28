# Vite library mode: build configuration
Read when: bundling a reusable package (UI components, SDK, utilities) with Vite, configuring entries/formats/externals/CSS/types, or debugging a library build.
Targets: Vite 8.x (Rolldown). Option names `build.lib`, `build.rolldownOptions` (formerly `rollupOptions`, verified in the Vite 8 migration guide); declaration plugin versions: verify.

## Minimal config
```ts
// vite.config.ts
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import dts from "vite-plugin-dts";                         // or emit types with `tsc --emitDeclarationOnly` (see below)
import { fileURLToPath } from "node:url";
import pkg from "./package.json" with { type: "json" };

export default defineConfig({
  plugins: [react(), dts({ tsconfigPath: "./tsconfig.build.json", rollupTypes: false })],
  build: {
    lib: {
      entry: { index: "src/index.ts", button: "src/button/index.ts" },        // multiple entries -> multiple files + subpath exports
      formats: ["es"],                                       // add "cjs" only if consumers need it
      fileName: (format, name) => `${name}.js`,
    },
    sourcemap: true,
    minify: false,                                           // libraries ship readable code; consumers minify
    cssCodeSplit: true,
    rolldownOptions: {
      external: [...Object.keys(pkg.peerDependencies ?? {}), ...Object.keys(pkg.dependencies ?? {}), /^react\/|^react-dom\//],
      output: { preserveModules: false },                    // consider preserving modules for best tree-shaking (verify option name in Rolldown)
    },
  },
});
```
Externalize every `peerDependency` and runtime `dependency` (and subpaths like `react/jsx-runtime`): bundling React into a library causes duplicate-React bugs. Use `react-jsx` runtime and externalize `react/jsx-runtime`.

## package.json for the output
```json
{
  "name": "@acme/ui", "version": "1.0.0", "type": "module", "sideEffects": ["**/*.css"],
  "files": ["dist"],
  "exports": {
    ".": { "types": "./dist/index.d.ts", "import": "./dist/index.js" },
    "./button": { "types": "./dist/button.d.ts", "import": "./dist/button.js" },
    "./styles.css": "./dist/ui.css",
    "./package.json": "./package.json"
  },
  "peerDependencies": { "react": "^18 || ^19", "react-dom": "^18 || ^19" },
  "scripts": { "build": "vite build", "check": "publint && attw --pack ." }
}
```
`types` first; `sideEffects` lists CSS so bundlers don't drop imported styles; subpath entries match `build.lib.entry` names. For CJS add `require` conditions with `.cjs` + `.d.cts` files.

## Types
| Option | Notes |
|---|---|
| `vite-plugin-dts` | convenient, generates per-file d.ts; verify compatibility with TS 7 and Vite 8 |
| `tsc -p tsconfig.build.json --emitDeclarationOnly` | most reliable; add `declaration`, `declarationMap`, `isolatedDeclarations` (TS 5.5+) |
| API Extractor (`rollupTypes`) | single bundled d.ts; verify TS 7 support |
Add `"build": "vite build && tsc -p tsconfig.build.json --emitDeclarationOnly"`. Don't leak path aliases into emitted declarations (use relative imports in public modules).

## CSS
- Single CSS file: `cssCodeSplit: false` -> `dist/ui.css` (name via `build.lib.cssFileName` or `assetFileNames`: verify option in your Vite minor); consumers import `@acme/ui/styles.css`.
- Per-component CSS: `cssCodeSplit: true`, CSS imported by the JS chunk (requires consumer bundler support; `sideEffects` lists css).
- Tailwind 4 libraries: ship compiled CSS or ship source tokens + `@source` guidance; avoid assuming the consumer's Tailwind config.
- CSS-in-JS: avoid runtime; if used, ensure SSR support.
Use CSS custom properties for theming and document the variables.

## Assets, env and globals
Inline small assets (`build.assetsInlineLimit`); large assets referenced via `new URL(..., import.meta.url)`; no `import.meta.env.VITE_*` secrets in libraries; `define` only for build constants; for UMD/IIFE builds (`formats: ["umd","iife"]`) set `name` and `output.globals`: note Vite 8 notes `import.meta.url` isn't polyfilled in UMD/IIFE output and `system`/`amd` formats are unsupported.

## Dev playground and workflow
Keep `playground/` or Storybook consuming the library source via alias (`@acme/ui` -> `../src`) for fast HMR; build in watch mode (`vite build --watch`) for linking into another app; verify with `npm pack` + install, not only `npm link` (duplicate React via symlinks needs `resolve.dedupe`/aliases).

## Multiple packages (monorepo)
pnpm/npm workspaces; each package builds with Vite lib mode; build order via Turborepo/Nx; internal source-only packages (no build) are simpler when only apps consume them; TypeScript project references for type-checking.

## Quality gates
`publint`, `@arethetypeswrong/cli --pack`, `size-limit` per entry, tree-shaking test (import one export in a tiny Vite app, check bundle), SSR import test (`node -e "import('@acme/ui')"` must not touch `window` at import), peer range test across React 18/19.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| "Invalid hook call"/two Reacts in consumer | React bundled into the library | externalize peers + subpaths |
| Consumers lose styles | CSS file not exported or `sideEffects: false` | export CSS, list in `sideEffects` |
| Types missing | `types` not first/path wrong, not emitted | fix exports; run d.ts emit |
| Large bundle for a single import | one big chunk, no per-component entries | multi-entry/preserve modules, `sideEffects` |
| `window is not defined` on SSR import | top-level browser access | guard or lazy access |
| `manualChunks` warnings | Vite 8 deprecation | remove for libraries (not needed) |
| Dev and prod outputs differ | alias-only playground | test packed artifact |

## Checklist
- [ ] Peers/deps externalized (incl. JSX runtime); minify off; ESM (+CJS if needed)
- [ ] `exports` with `types` first; CSS exported and in `sideEffects`
- [ ] Types emitted without alias leaks; publint + attw clean
- [ ] Tested via packed tarball, SSR import, tree-shaking, peer ranges
