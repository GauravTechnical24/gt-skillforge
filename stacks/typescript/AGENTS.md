# AGENTS.md (TypeScript)
Stack: TypeScript 7 (or 6) · `strict` · ESM
Commands: `npx tsc --noEmit` · linter · tests
Rules: no `any` (use `unknown` + narrowing); validate external data at runtime then infer types; discriminated unions over flags; do not loosen `tsconfig` to silence errors.
Skills to use: typescript, typescript-patterns.
