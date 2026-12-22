# AGENTS.md (BaaS backend: Supabase or Firebase)
Rules: authorization lives in RLS policies (Supabase) or Security Rules (Firebase), written default-deny and tested; service/secret keys and Admin credentials never reach a client; separate dev/staging/prod projects; schema changes only via committed migrations; ask before touching production.
Skills to use: supabase | firebase, postgres, sql-design, dev-security.
