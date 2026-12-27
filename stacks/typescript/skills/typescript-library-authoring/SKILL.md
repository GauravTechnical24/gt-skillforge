---
name: typescript-library-authoring
description: Use when publishing a TypeScript library or SDK: package exports and types, ESM/CJS dual builds, declaration files, type tests, semver for types, Changesets, provenance and CI release.
---

# TypeScript library authoring

## Quick rules
- `exports` map is the public API; put `types` first inside every condition; ship `files` allowlist; set `engines`, `license`, `sideEffects` accurately.
- ESM-first (`"type": "module"`); add CJS only when consumers need it, with separate `.d.cts`; avoid stateful singletons across both builds.
- Library tsconfig: `declaration`, `declarationMap`, `isolatedDeclarations`, `verbatimModuleSyntax`, `types: []`, `nodenext`, explicit `.js` extensions, explicit `rootDir`/`outDir`.
- One `src/index.ts` with explicit named exports; no `export *` from internals; no path aliases or ambient globals in emitted declarations.
- Don't minify; externalize `dependencies` and `peerDependencies`; mark optional peers.
- Types are API: changing inference or narrowing a parameter is breaking; deprecate with `@deprecated` for at least one minor before removal.
- Validate every build: `npm pack --dry-run`, `publint`, `@arethetypeswrong/cli --pack .`; install the tarball into fresh consumer fixtures (bundler, nodenext ESM, CJS).
- Test runtime with Vitest and types with `expectTypeOf`/`*.test-d.ts` including `@ts-expect-error` negative cases.
- CI matrix covers declared Node and minimum TypeScript versions.
- Release with Changesets or release-please from CI only; publish with provenance (`id-token: write`), 2FA, scoped tokens or trusted publishing (verify current npm docs); pin actions by SHA.
- TSDoc on every export; README with supported Node/TS table; migration guide per major.
- Check TS 7 compatibility of API Extractor and TypeDoc before relying on them (verify).

## Decision table
| Consumers | Ship |
|---|---|
| Modern Node/bundlers | ESM only |
| Mixed, older CJS apps | ESM + CJS with per-format types |
| Same monorepo only | source-only internal package |
| UI components with CSS | Vite library mode + declaration plugin |

## References
| File | Read when |
|---|---|
| `references/package-exports-declarations.md` | package.json exports, dual builds, tsconfig, build tools, d.ts validation |
| `references/release-testing-compat.md` | type tests, consumer fixtures, semver for types, Changesets, CI publish, support policy |
