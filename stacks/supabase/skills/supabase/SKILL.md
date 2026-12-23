---
name: supabase
description: Use for Supabase: Postgres + RLS, Auth, Storage, Edge Functions, Realtime, new API keys, CLI migrations, local dev, client SDK security.
---

# Supabase

Facts and dates: `references/versions.md`.

- **Keys:** use the new **publishable** (`sb_publishable_…`, client) and **secret** (`sb_secret_…`, server only) API keys; legacy `anon`/`service_role` JWT keys are deprecated by end of 2026. A secret/service key bypasses RLS: never ship it to a browser/app, never prefix it `NEXT_PUBLIC_`/`VITE_`/`EXPO_PUBLIC_`.
- **RLS is mandatory:** every table exposed via the Data API has `ENABLE ROW LEVEL SECURITY` and explicit policies (`USING` for read/delete, `WITH CHECK` for insert/update) tied to `auth.uid()`; index columns used in policies; test with `SET ROLE authenticated` + JWT claims; views need `security_invoker = true`. New `public` tables are no longer exposed to the Data API by default (enforced for all projects from 2026-10-30): grant explicitly.
- **Auth:** `supabase.auth` (email, OAuth, magic link, OTP); on the server verify the user via `getUser()` (or verify the JWT with the project's signing keys) and never trust `getSession()` data server-side; SSR frameworks use `@supabase/ssr` with cookie handling; keep redirect URLs allowlisted.
- **Schema as code:** `supabase init`, `supabase start` (local stack), `supabase migration new`, `supabase db diff`/`db push`; migrations in `supabase/migrations/` committed; since CLI v3.4.0 `init` writes `supabase/config.jsonc` (older: `config.toml`); generate types: `supabase gen types typescript`.
- **Storage:** private buckets by default; policies on `storage.objects`; signed URLs for private files; size/MIME limits.
- **Edge Functions (Deno):** validate JWT/inputs, secrets via `supabase secrets set`, CORS handled explicitly, keep functions small.
- **Realtime:** enable per table; RLS applies to Postgres Changes; limit payloads/channels.
- **Performance:** pooler (Supavisor) connection strings for serverless, direct for migrations; apply normal Postgres tuning (EXPLAIN, indexes, pooling).
- Ask before running anything against the production project (`db push`, key rotation, policy changes).
