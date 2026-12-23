# Verified version facts (snapshot 2026-12-21 to 2026-12-23)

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
| Python | 3.15.0 released 2026-10-09 (3.15.3 on 2026-12-08), 3.14.11 on 2026-12-08; 3.15: PEP 810 lazy imports, frozendict, UTF-8 default | python.org release pages, docs.python.org/3.15/whatsnew |
| FastAPI | 0.163.x (2026-11), pre-1.0; Python 3.15 support added; 3.10 dropped in the 0.162.x series | fastapi.tiangolo.com release notes |
| Django | 6.1 (2026-08-05; 6.1.4 security release 2026-12-02); 6.2 LTS due April 2027; 5.2 LTS to April 2028; annual releases from 2028 | djangoproject.com |
| Go | 1.27 (2026-08-19): generic methods, encoding/json/v2, uuid package; 1.25 unsupported; `go fix` modernizers since 1.26 | go.dev/doc/go1.27 |
| Rust | 1.100.0 (2026-11-12): never type stable, Cargo dependency cooldowns; edition 2024; 1.101 expected about 2026-12-24 | blog.rust-lang.org, infoq (secondary) |
| Java | 25 LTS; 27 GA 2026-09-15 (non-LTS); 26 also released | oracle.com announcement, openjdk.org |
| Spring Boot | 4.2.0 (2026-11-19); 4.1.0 (2026-06-10); 3.5 OSS support ended 2026-06-30; Framework 7, Jakarta EE 11, Jackson 3; no LTS label | spring.io blog |
| Kotlin | 2.5.0 (2026-12-02); 2.4 (2026-06-03) supported to 2027-12-03; K2 only from 2.4; context parameters stable in 2.4 | kotlinlang.org |
| .NET / C# | .NET 11 (2026-11-10, STS) with C# 15 union types; .NET 10 LTS; both supported to 2028-11-14; .NET 8 and 9 EOS 2026-11-10 | devblogs.microsoft.com/dotnet, infoq (secondary) |
| PHP | 8.6.0 (2026-11-19); 8.5 active support to end of 2027 | php.net |
| Laravel | 13 (2026-03-17): PHP 8.3+, bug fixes to Q3 2027, security fixes to March 2028; Laravel 12 security fixes to 2027-02-24; upper PHP bound differs between sources (8.5 vs 8.6): check `composer.json` | laravel.com/docs/13.x/releases |

## Tool integration facts (checked this session)
- Agent Skills open standard: progressive disclosure (name/description → SKILL.md → references).
- Claude Code reads `CLAUDE.md`; import AGENTS.md with `@AGENTS.md` (symlink needs admin/Developer Mode on Windows). Skills: `~/.claude/skills`, `.claude/skills`.
- Codex: `~/.codex/AGENTS.md` (or `AGENTS.override.md`) + repo/nested `AGENTS.md`; skills `.agents/skills` and `~/.agents/skills`.
- VS Code/Copilot skills: `.github/skills`, `.claude/skills`, `.agents/skills`; personal `~/.copilot/skills`, `~/.claude/skills`, `~/.agents/skills`.
- Cursor: reads `AGENTS.md` and `CLAUDE.md`; rules `.cursor/rules/*.mdc` (frontmatter required; plain `.md` ignored there); skills from `.agents/skills` and `.cursor/skills`.
- Windsurf: `AGENTS.md` root = always-on, subdirectory = glob-scoped; rules in `.windsurf/rules` (newer docs also mention `.devin/rules`); skills dir `.windsurf/skills` (from secondary sources).
- Antigravity and Gemini CLI paths: see their guides.

## Official skills pages checked 2026-12-22/23
Flutter (docs.flutter.dev/ai/agent-skills, repo flutter/agent-plugins), Expo (docs.expo.dev/skills, expo/skills), Supabase (supabase/agent-skills) and Android (developer.android.com/tools/agents/android-skills) were opened and confirmed. Install commands in the README are as those pages state them.

## Not verified
Python 3.15 lazy-import syntax and some library minor versions inside skills (check `uv add`/`cargo add`/`composer require` for current versions); Go 1.27 goroutine-leak-profile default; Spring Boot 4 test annotations (`@MockitoBean`) on your exact minor; Laravel 13 upper PHP bound; Cursor/Windsurf user-level skill paths; global instruction files for Cursor, Copilot, Gemini CLI, Windsurf; Windows PowerShell wrapper; foldable iPhone hardware; iOS 27 SDK deadline day; React 19.3 stable; RN 0.89 release; npm versions of go_router/dio/drift and similar (use the package manager to resolve).
