# AGENTS.md (Supabase)
Stack: Supabase (Postgres, Auth, Storage, Edge Functions) · CLI v3
Rules: authorization lives in RLS policies, default-deny and tested; secret keys never reach a client (use the publishable key in apps); schema changes only via committed migrations; separate dev/staging/prod; ask before touching production.
Skills to use: supabase.
