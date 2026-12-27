# AGENTS.md (TypeScript)
Stack: TypeScript 7 (or 6) · `strict` · ESM · `moduleResolution` bundler or nodenext
Commands: `npx tsc --noEmit` (or `tsc -b`) · linter · tests
Rules: no `any` (use `unknown` + narrowing); validate external data at runtime then infer types; discriminated unions + exhaustive switch; set `types` and `rootDir` explicitly (TS 7 defaults changed); do not loosen `tsconfig` to silence errors.
Skills to use: typescript, typescript-patterns, typescript-library-authoring.
