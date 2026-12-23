# dev-skills-kit

Ready-made instructions and skills that teach AI coding agents (Claude Code, Codex, Cursor, VS Code with Copilot, Antigravity, Gemini CLI, Windsurf and others) how to build with **your** language and framework, without wasting tokens.

- **One folder per stack.** Each language or framework lives in `stacks/<name>/` with its own README, starter `AGENTS.md` and skills. Stacks do not depend on each other: install only what you use.
- **Only the shared part is common.** `common/` holds the workflow skills (discover, feature, debug, review, test gate, security, ADR) and a short core `AGENTS.md`.
- **Cheap by design.** The agent sees only each skill's name and description until a task matches. Typical setups idle at about 500 to 900 tokens of skills plus about 900 to 1,050 tokens of instructions.
- **29 stacks, 99 skills,** checked against official release pages on 2026-12-22. Dated facts and sources are in every stack README and in [docs/VERSIONS.md](docs/VERSIONS.md).

## Quick start (3 steps)

```bash
git clone https://github.com/<you>/dev-skills-kit.git && cd dev-skills-kit

# 1. Let the installer look at your project and suggest stacks
python3 scripts/install.py --detect --target /path/to/your/project

# 2. Install what it suggested (edit the list as you like)
python3 scripts/install.py --stacks python,fastapi,postgres --tools agents,claude --instructions --target /path/to/your/project

# 3. Open the project in your AI tool and try: "Use dev-discover to map this project"
```

Requires Python 3 only (standard library). Works on macOS, Linux and Windows (`py -3 scripts/install.py ...`). Add `--dry-run` to see what would change; nothing existing is overwritten (`AGENTS.md` is only created if absent).

## Pick your stacks

Browse the full list with details in [stacks/README.md](stacks/README.md). Common combinations:

| I am building... | `--stacks` |
|---|---|
| Flutter app | `flutter` + `firebase` or `supabase` |
| Native Android | `android,kotlin` |
| Native iOS | `ios` |
| React Native / Expo | `react-native,typescript` |
| Next.js site or app | `nextjs,react,typescript` + `supabase` or `postgres` |
| React SPA with Vite | `vite,react,typescript` |
| Static site | `html-css,javascript` |
| Node API with Express | `express,node,typescript,postgres` |
| Python API | `python,fastapi,postgres` |
| Django site | `python,django,postgres` |
| Go service | `go,postgres` |
| Rust service | `rust,postgres` |
| Java Spring Boot service | `java,spring-boot,postgres` |
| Kotlin server (Ktor) | `kotlin` |
| .NET web API | `dotnet,postgres` |
| PHP / Laravel | `php,laravel,mysql` |

| Category | Stacks |
|---|---|
| Mobile | `flutter` `android` `ios` `react-native` |
| Web front end | `html-css` `react` `nextjs` `vite` |
| Languages and runtimes | `javascript` `typescript` `node` `python` `go` `rust` `java` `kotlin` `dotnet` `php` |
| Backend frameworks | `express` `fastapi` `django` `spring-boot` `laravel` |
| Databases and BaaS | `sql` `postgres` `mysql` `sqlite` `firebase` `supabase` |

Need a different mix? Install single skills with `--skills nextjs,postgres-ops` (add `--no-common` to skip the workflow skills).

## Set up your AI tool

Pick the tool, run the command, then open a **new** chat. Each guide has the exact paths, how to verify and tool-specific tips.

| Tool | Skills folder (project) | Instructions file | Install `--tools` | Guide |
|---|---|---|---|---|
| Claude Code | `.claude/skills` | `CLAUDE.md` (imports `@AGENTS.md`) | `claude` | [guide](docs/tools/claude-code.md) |
| OpenAI Codex | `.agents/skills` | `AGENTS.md`, `~/.codex/AGENTS.md` | `codex` or `agents` | [guide](docs/tools/codex.md) |
| Cursor | `.agents/skills`, `.cursor/skills` | `AGENTS.md` | `agents` (+`cursor`) | [guide](docs/tools/cursor.md) |
| VS Code + Copilot | `.github/skills`, `.agents/skills` | `AGENTS.md`, `.github/copilot-instructions.md` | `agents,copilot` | [guide](docs/tools/vscode-copilot.md) |
| Google Antigravity | `.agents/skills` | `AGENTS.md` / `GEMINI.md` | `antigravity` | [guide](docs/tools/antigravity.md) |
| Gemini CLI | `.gemini/skills`, `.agents/skills` | `GEMINI.md` | `agents` or `gemini` | [guide](docs/tools/gemini-cli.md) |
| Windsurf | `.windsurf/skills` | `AGENTS.md` | `windsurf` | [guide](docs/tools/windsurf.md) |
| Anything else | see your tool's docs | `AGENTS.md` | `agents` | [guide](docs/tools/other-tools.md) |

Use several tools on one repo by listing them: `--tools agents,claude,copilot`. Duplicate folders are installed once. User-wide install (all projects on your machine): add `--scope global` (Cursor and Windsurf have no verified user-level path, so install those per project).

Full walkthrough: [docs/SETUP.md](docs/SETUP.md).

## How to use it day to day

1. **Once per project:** run the installer, then fill the "Project specifics" block of `AGENTS.md` with your real commands (build, test, lint).
2. **Each feature:** describe the task, or name a skill: `Use dev-feature to add password reset`. Start with `dev-discover` in an unfamiliar repo.
3. **Before merging:** `dev-review`, `dev-test-gate`, `dev-security`.
4. **Keep chats short:** one task per conversation; record lasting decisions with `dev-adr`.
5. Reusable prompt and spec templates: `common/templates/` (copied to `.ai/templates/` with `--templates`).

## What is inside

```
AGENTS.md rules ........ common/AGENTS.md          always on, about 650 tokens
workflow skills ........ common/skills/<skill>/SKILL.md
templates .............. common/templates/         prompt, spec, plan, bug report, ADR
one stack per folder ... stacks/<name>/
    README.md           generated: skills table, versions checked, prompts, sources
    AGENTS.md           small stack-specific rules (under 300 tokens)
    stack.json          title, category, versions, sources, prompts (source of the README)
    skills/<skill>/SKILL.md [+ references/*.md]
docs/                   SETUP, TOKEN-OPTIMIZATION, VERSIONS, tools/<tool>.md
scripts/                install.py, validate.py, gen_docs.py, new_stack.py
```

A skill is a folder with a `SKILL.md`: short frontmatter (`name`, `description`) and under 150 lines of rules. Long detail sits in `references/` and is read only when the skill says so.

## Token cost (estimates, characters / 4)

| Setup | Skills idle | Always-on instructions |
|---|---:|---:|
| Go service + Postgres | ~505 | ~850 |
| Laravel + MySQL | ~555 | ~950 |
| FastAPI + Postgres | ~590 | ~980 |
| Next.js + React + TypeScript + Supabase | ~635 | ~1,050 |
| Spring Boot + Java + Postgres | ~660 | ~970 |
| Flutter + Firebase (16 Flutter skills) | ~895 | ~890 |
| All 99 skills | ~4,150 | n/a |

A matched skill body adds roughly 300 to 900 tokens once, when needed. Run `python3 scripts/validate.py .` for the live numbers and [docs/TOKEN-OPTIMIZATION.md](docs/TOKEN-OPTIMIZATION.md) for habits that save more.

## Official skills from framework teams

Several teams publish their own skills. They are good companions: install theirs for version-specific API detail, and use this kit for the workflow, review and token budget.

| Stack | Official source |
|---|---|
| Flutter / Dart | [docs.flutter.dev/ai/agent-skills](https://docs.flutter.dev/ai/agent-skills) (`npx skills add flutter/agent-plugins --skill '*' --agent universal --yes`) |
| Expo / React Native | [docs.expo.dev/skills](https://docs.expo.dev/skills/) (`npx skills add expo/skills`) |
| Supabase | [supabase.com/docs/guides/getting-started/ai-skills](https://supabase.com/docs/guides/getting-started/ai-skills) (`npx skills add supabase/agent-skills`) |
| Android | [developer.android.com/tools/agents/android-skills](https://developer.android.com/tools/agents/android-skills) (`android skills add <name>`) |

Check each project's license before copying anything from it; this repo does not copy their content.

## Keep it current and contribute

- Every stack README shows when it was last checked and links its sources.
- Update a stack: edit `stacks/<name>/skills/*/SKILL.md` and `stack.json`, then `python3 scripts/gen_docs.py && python3 scripts/validate.py .`.
- Add a language or framework: `python3 scripts/new_stack.py <name> --category language --title "Title"`, fill in the TODOs, validate. Guide: [CONTRIBUTING.md](CONTRIBUTING.md).
- CI runs the validator and an installer smoke test on every push (`.github/workflows/validate.yml`).

## Limits, stated plainly

- Instructions and skills are **guidance, not enforcement**. Enforce must-never rules with hooks, permissions, linters, tests and CI.
- Versions change weekly. The kit records dates and sources; re-check anything marked "verify" (see [docs/VERSIONS.md](docs/VERSIONS.md)).
- Tested installer behavior: Linux. The Windows wrapper (`install.ps1`) and some user-level tool paths are not tested or not verified: see the guides.
- Skills are written to be correct and compact, but a human who knows the stack should review them before a team relies on them.

## License

MIT. See [LICENSE](LICENSE).
