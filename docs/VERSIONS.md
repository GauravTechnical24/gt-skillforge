# Verified version facts (snapshot 2026-12-21/22)

Re-verify before relying on any line. Sources are official release pages unless marked.

| Area | Fact | Source |
|---|---|---|
| Flutter / Dart | Flutter 3.50, Dart 3.14; bundled Material/Cupertino deprecated for `material_ui`/`cupertino_ui`; AGP ≥9.1.1, Gradle ≥9.3.1, KGP ≥2.4.10, JDK 17; iOS min 15; UIScene required | docs.flutter.dev, dart.dev |
| Android | Android 17 = API 37 (2026-06-16); Play targetSdk 36 since 2026-08-31, API 37 by Aug 2027 (per Android blog); Compose BOM 2026.12.00; androidx.window 1.5.0; AGP 9.x, Kotlin 2.4.x | developer.android.com |
| iOS | Xcode 27 / Swift 6.4 / iOS 27 (2026-09-14); App Store needs iOS 26 SDK now, iOS 27 SDK announced for Apr 2027 (date unconfirmed); UIScene required with iOS 27 SDK | developer.apple.com |
| React Native | 0.88 (2026-10-19; New Arch only since 0.82; Hermes V1 default since 0.84; bundles React 19.3.0); 0.89 scheduled 2026-12-07 (verify) | reactnative.dev |
| Expo | SDK 58 (RN 0.88, iOS 27); SDK 57 = RN 0.86; SDK 56 = RN 0.85 + React 19.2; Expo UI stable in 56 | expo.dev/changelog |
| React | 19.2.x (19.2.8, 2026-07-21); Compiler 1.0 stable; 19.3 status: verify | react.dev |
| Next.js | 16.5 (2026-12-02); 16.4 (2026-10-06); Cache Components; Turbopack default; `middleware.ts` deprecated | nextjs.org/blog |
| Vite | 8.1 (2026-06-23); Rolldown; Node 20.19+/22.12+ | vite.dev/blog |
| TypeScript | 7.0 (2026-07-08, native Go compiler); 6.0 (2026-03-23) last JS-based | devblogs.microsoft.com/typescript |
| Tailwind CSS | 4.3.x (4.3.1 on 2026-06-12) | tailwindcss.com, releases feed (secondary) |
| React Router / TanStack | React Router v8.0.0 (2026-06-17; `react-router-dom` removed); TanStack Start 1.0 (2026-10-13, needs Vite 8) | reactrouter.com, tanstack.com |
| Node.js | 26 LTS (2026-10-28, EOL 2029-04-30); 24 maintenance; 22 until 2027-04-30; 20 EOL; one major/yr from 27 | nodejs.org |
| Express | 5.x default (5.2.x seen), 4.x maintenance (EOL no sooner than 2026-10-01); Node ≥18 | expressjs.com, tuxcare (secondary) |
| PostgreSQL | 19 released 2026-11-19; minors 18.7/17.12/16.16/15.20/14.25 (2026-11-12) | postgresql.org |
| MySQL | 9.7 LTS (2026-04-21), 8.4 LTS; 8.0 EOL Apr 2026; calendar versions 26.7/26.10 | oracle blogs, dev.mysql.com |
| SQLite | 3.54.1 (2026-10-16); 3.53.1 fixed a WAL-reset corruption bug | sqlite.org |
| Supabase | publishable/secret keys; legacy keys deprecated by end of 2026; Data API exposure change enforced 2026-10-30; CLI v3 | supabase.com/changelog |
| Firebase | JS SDK 13.4.0, Admin Node 14 (Node ≥22), CLI 15.x, SQL Connect (ex-Data Connect), App Check enforced for AI Logic from 2026-11-02 | firebase.google.com release notes |

## Tool integration facts (checked this session)
- Agent Skills open standard: progressive disclosure (name/description → SKILL.md → references).
- Claude Code reads `CLAUDE.md`; import AGENTS.md with `@AGENTS.md` (symlink needs admin/Developer Mode on Windows). Skills: `~/.claude/skills`, `.claude/skills`.
- Codex: `~/.codex/AGENTS.md` (or `AGENTS.override.md`) + repo/nested `AGENTS.md`; skills `.agents/skills` and `~/.agents/skills`.
- VS Code/Copilot skills: `.github/skills`, `.claude/skills`, `.agents/skills`; personal `~/.copilot/skills`, `~/.claude/skills`, `~/.agents/skills`.
- Cursor: reads `AGENTS.md` and `CLAUDE.md`; rules `.cursor/rules/*.mdc` (frontmatter required; plain `.md` ignored there); skills from `.agents/skills` and `.cursor/skills`.
- Windsurf: `AGENTS.md` root = always-on, subdirectory = glob-scoped; rules in `.windsurf/rules` (newer docs also mention `.devin/rules`); skills dir `.windsurf/skills` (from secondary sources).
- Antigravity and Gemini CLI paths: see their guides.

## Not verified
Cursor/Windsurf user-level skill paths; global instruction files for Cursor, Copilot, Gemini CLI, Windsurf; Windows PowerShell wrapper; foldable iPhone hardware; iOS 27 SDK deadline day; React 19.3 stable; RN 0.89 release; npm versions of go_router/dio/drift and similar (use the package manager to resolve).
