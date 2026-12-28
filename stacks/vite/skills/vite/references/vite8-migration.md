# Migrating to Vite 8 (Rolldown + Oxc)
Read when: upgrading from Vite 5/6/7, fixing build or dev errors after the upgrade, converting config options, or updating plugins.
Targets: Vite 8.x. Option names below are from vite.dev/guide/migration and the Vite 8 announcement (retrieved 2026-12). The migration page is authoritative: re-check it for your exact minor.

## What changed
Vite 8 uses **Rolldown** (Rust bundler) as the single bundler for dev dependency optimization and production builds (replacing esbuild + Rollup), and **Oxc** for JS transforms/minification, **Lightning CSS** for CSS minification. Vite is distributed as ESM only. Node 20.19+ or 22.12+ (Node 20 is EOL: prefer 24/26). A compatibility layer auto-converts many old `esbuild`/`rollupOptions` settings: deprecated but working.

## Upgrade path
1. Large/complex projects: first try the `rolldown-vite` package on Vite 7, fix issues, then move to Vite 8.
2. `npm i -D vite@^8 @vitejs/plugin-react@^6 vitest@^4` (match Vitest to Vite per its compatibility table; verify).
3. Run `vite build` and `vite dev`; read deprecation warnings.
4. Convert deprecated options (table below); update third-party plugins; re-run tests and compare bundle size/output.
5. Check browser targets: new default `baseline-widely-available` raised minimums.

## Config conversions
| Old | New / status |
|---|---|
| `build.rollupOptions` | `build.rolldownOptions` (rename; old deprecated) |
| `worker.rollupOptions` | `worker.rolldownOptions` |
| `build.rollupOptions.watch.chokidar` | `build.rolldownOptions.watch.watcher` |
| `build.rollupOptions.output.manualChunks` (object) | removed; function form deprecated -> Rolldown `codeSplitting` |
| `build.commonjsOptions` | no-op |
| `optimizeDeps.esbuildOptions` | `optimizeDeps.rolldownOptions` (auto-converted: `minify`->`output.minify`, `treeShaking`->`treeshake`, `define`->`transform.define`, `loader`->`moduleTypes`, `resolveExtensions`->`resolve.extensions`, `mainFields`->`resolve.mainFields`, `conditions`->`resolve.conditionNames`, `preserveSymlinks`->inverted `resolve.symlinks`) |
| `esbuild` (JSX/define/inject) | `oxc` (`esbuild.jsx*`->`oxc.jsx*`, `esbuild.define`->`oxc.define`, `jsxInject/include/exclude` same names); `esbuild.banner/footer` need a transform plugin; `esbuild.supported` unsupported |
| `build.minify: "esbuild"` | Oxc minifier default; `esbuild` value deprecated (needs esbuild installed); `esbuild.drop` -> `build.rolldownOptions.output.minify.compress.drop*` |
| `build.cssMinify: "esbuild"` | Lightning CSS default |
| `resolve.alias[].customResolver` | plugin with `resolveId` hook, `enforce: "pre"` |
| `output.format: "system" \| "amd"` | no longer supported |
| `legacy.inconsistentCjsInterop: true` | temporary shim to restore old CJS default-import behaviour |

## Default browser targets (build.target "baseline-widely-available")
Chrome 107->111, Edge 107->111, Firefox 104->114, Safari 16.0->16.4.

## Plugin API changes (for plugin authors)
- Rolldown assigns module types from extensions: plugins that convert non-JS to JS in `load`/`transform` may need `moduleType: "js"`.
- `transformWithEsbuild` deprecated -> `transformWithOxc`; `parseAst`/`parseAstAsync` deprecated -> `parseSync`/`parse`.
- Don't assign `bundle[foo] = ...`: use `this.emitFile()`; `structuredClone(bundle)` fails: clone `{ ...bundle }`.
- Parallel Rollup hooks now run sequentially; removed hooks: `shouldTransformCachedModule`, `resolveImportMeta`, `renderDynamicImport`.
- `import.meta.hot.accept` no longer accepts URLs (pass id).
- Comments are removed before `renderChunk`.
- `require()` of externalized modules stays `require`: use `esmExternalRequirePlugin` (exported from `vite`) to convert.
- `import.meta.url` isn't polyfilled in UMD/IIFE output (becomes `undefined`).
- Browser/module field sniffing removed: `resolve.mainFields` order is respected.
- `build()` throws `BundleError` with `.errors`.

## New things worth using
`devtools` option (Vite Devtools), `resolve.tsconfigPaths` (opt-in alias support from tsconfig), built-in `emitDecoratorMetadata` support (no extra plugin), `.wasm?init` in SSR, `server.forwardConsole`, `@vitejs/plugin-react` v6 (Oxc React Refresh, no Babel dependency, smaller install; React Compiler through the `reactCompilerPreset` helper + `@rolldown/plugin-babel`: check plugin README). Install size is ~15 MB larger than Vite 7 (lightningcss + Rolldown binary).

## Frameworks and ecosystem
Check each integration's Vite 8 support before upgrading: React Router framework mode (needs Vite 7+, environment API), TanStack Start 1.0 (needs Vite 8), SvelteKit/Astro/Nuxt/Solid/Vue plugins (verify versions), Vitest 4 (verify), Storybook (verify), Sentry/PWA/legacy plugins (verify). Use `npm ls vite` to ensure a single Vite copy.

## Verification
```bash
npm run build && npx vite preview &      # smoke
npx vitest run
npx size-limit                            # compare with pre-upgrade numbers
```
Diff `dist` structure and sizes; test dynamic imports, workers, CSS order, `import.meta.glob`, CJS-only deps, env replacement, SSR build if used, source maps. Watch for default-export interop differences (`legacy.inconsistentCjsInterop`).

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `x is not a function` from a CJS dep default import | stricter CJS interop | named import/default `.default` or temporary legacy flag |
| Warning: `rollupOptions` deprecated | old option name | rename to `rolldownOptions` |
| Plugin crashes in `transform` | uses removed Rollup APIs | update plugin or replace |
| `esbuild` not found | `build.minify: "esbuild"` retained | remove option or install esbuild |
| Output works in Chrome, fails in older Safari | new target default (16.4) | lower `build.target` deliberately |
| Decorators metadata missing | previously via plugin | use built-in `emitDecoratorMetadata` support (verify tsconfig) |
| Two Vite versions | plugin peer deps | dedupe via overrides |

## Checklist
- [ ] Node 20.19+/22.12+ (prefer LTS 24/26); plugins updated for Vite 8
- [ ] No deprecation warnings left; options converted
- [ ] Targets reviewed; bundle size/behaviour compared
- [ ] CI runs build + tests + preview smoke on the new version
