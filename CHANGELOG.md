# Changelog

## 2.0.0 (2026-12-23)
- **Breaking layout change:** `packs/` replaced by one self-contained folder per language or framework in `stacks/`, plus `common/` for workflow skills. Installer flag `--packs` is now `--stacks`.
- 29 stacks, 99 skills. New stacks: python, fastapi, django, go, rust, java, spring-boot, kotlin, dotnet, php, laravel. Split web stacks: html-css, javascript, typescript, react, nextjs, vite, node, express. Split databases: sql, postgres, mysql, sqlite, firebase, supabase.
- Deeper skills for existing stacks: android-testing-perf, ios-testing-ui, rn-testing-release, web-performance, typescript-patterns, react-forms-ui, nextjs-deploy-seo, node-testing-ci, express-auth-security, postgres-ops.
- Installer: `--detect`, `--auto`, `--no-common`, per-stack `AGENTS.md` sections and templates. New `scripts/gen_docs.py` (generated stack READMEs) and `scripts/new_stack.py`.
- Validator: stacks may not name each other's skills; stack `AGENTS.md` limited to 300 tokens; generated docs must be current.
- New README, setup guide and per-tool guides.

## 1.0.0 (2026-12-22)
- Initial release: 52 skills in 9 packs.
