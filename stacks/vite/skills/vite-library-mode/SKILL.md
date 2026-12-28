---
name: vite-library-mode
description: Use when building a reusable package with Vite library mode: build.lib entries and formats, externals and peers, CSS handling, type declarations, exports map, publishing and consumer testing.
---

# Vite library mode

## Quick rules
- `build.lib` with named `entry` map (one output per public entry), `formats: ["es"]` (add `cjs` only if consumers need it), `minify: false`, `sourcemap: true`.
- Externalize every `peerDependency` and runtime `dependency`, including subpaths such as `react/jsx-runtime` (bundled React causes invalid-hook and duplicate-React bugs). Use `build.rolldownOptions.external` (Vite 8 name).
- `package.json`: `"type": "module"`, `exports` with `types` first, `files: ["dist"]`, `sideEffects` listing CSS, peer ranges tested at both ends.
- Types: `tsc --emitDeclarationOnly` with `declaration`, `declarationMap`, `isolatedDeclarations`, or `vite-plugin-dts` (verify TS 7/Vite 8 support); never leak path aliases into declarations.
- CSS: export one stylesheet (`cssCodeSplit: false`) or per-component CSS with `sideEffects` set; theme with CSS custom properties; don't assume the consumer's Tailwind config.
- Client components must keep `"use client"` in emitted entries for Next.js/RSC consumers (verify the directive survives bundling).
- No top-level browser access (SSR import must not touch `window`); no `import.meta.env` secrets; no `postinstall`.
- Develop against source with an alias playground or Storybook; verify the packed artifact (`npm pack` then install), not only `npm link`.
- Gates: `publint`, `@arethetypeswrong/cli --pack`, `size-limit` per entry, tree-shaking fixture, SSR import test, peer range matrix (React 18/19).
- Release with Changesets or release-please from CI only, provenance on, 2FA, deprecate before removing, migration guide per major.
- Vite 8 notes: `system`/`amd` formats are unsupported, `import.meta.url` isn't polyfilled in UMD/IIFE builds, `manualChunks` is not needed for libraries.

## References
| File | Read when |
|---|---|
| `references/library-build-config.md` | vite.config for libraries, exports map, types, CSS, assets, monorepos, quality gates |
| `references/library-release-compat.md` | support matrix, consumer fixtures, Next/RSC notes, versioning, CI publish, deprecation policy |
