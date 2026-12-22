# TypeScript versions (checked 2026-12-22)

- 6.0 released 2026-03-23 ("bridge" release; `--stableTypeOrdering` helps compare with 7).
- 7.0 released 2026-07-08, published as the `typescript` package with the `tsc` binary; native, shared-memory parallel.
- Keep tools that need the old API on `"typescript": "npm:@typescript/typescript6@^6.0.2"` and add `"@typescript/native": "npm:typescript@^7.0.2"` to run 7's `tsc` (from the TS 7.0 announcement).
- Source: devblogs.microsoft.com/typescript.
