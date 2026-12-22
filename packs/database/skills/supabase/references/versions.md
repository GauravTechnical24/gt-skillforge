# Supabase facts (checked 2026-12-22)

- New API key model: publishable `sb_publishable_…` replaces `anon`; secret `sb_secret_…` replaces `service_role`; legacy keys work in parallel and will be removed/deprecated by the end of 2026 (docs: supabase.com/docs/guides/getting-started/api-keys). Secret keys detected in public GitHub repos are auto-revoked.
- Data API change: new tables in `public` not exposed by default: opt-in earlier, default for new projects 2026-05-30, enforced on all projects 2026-10-30.
- OpenAPI spec no longer returned to anon-key requests (new projects 2026-03-11, all projects 2026-04-08).
- Supabase CLI v3.0.0 is the current major (npm, Homebrew, Scoop install it by default); v3.4.0 (2026-11-24) writes `config.jsonc` on `supabase init`.
- Self-hosted: default `API_EXTERNAL_URL` includes `/auth/v1` from the week of 2026-07-06 (SAML IdP endpoints change).
- Sources: supabase.com/changelog, supabase.com/blog/supabase-security-2025-retro.
