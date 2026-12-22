# AGENTS.md (Node + Express API)
Stack: Node 26 LTS (or 24) · Express 5 · TypeScript strict · DB: <Postgres | MySQL | SQLite> · Validation: Zod
Commands: `npm ci` · `npm run lint` · `npx tsc --noEmit` · `npm test` · `npm run build`
Rules: app/server split; schema-validate every input; authz in services; central error handler; parameterized queries; graceful shutdown; migrations forward-only.
Skills to use: nodejs, express, api-design, sql-design, postgres|mysql|sqlite, dev-security.
