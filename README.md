# dev-skills-kit

Token-lean **Agent Skills** and an `AGENTS.md` core for AI coding agents, covering mobile (Flutter, Android, iOS, React Native), web (HTML, CSS, JavaScript, TypeScript, React, Vite, Next.js, TanStack, React Router), backend (Node.js, Express) and databases (PostgreSQL, MySQL, SQLite, Firebase, Supabase).

It works with any agent that reads `AGENTS.md` and the open Agent Skills format (`SKILL.md`): **Claude Code, Codex, Cursor, GitHub Copilot / VS Code, Antigravity, Gemini CLI, Windsurf**.

Versions and platform rules were checked against official sources on **2026-12-21/22** (see [docs/VERSIONS.md](docs/VERSIONS.md)). Anything unverified is marked "verify".

## Why it is cheap

| Layer | Loaded | Cost |
|---|---|---|
| `AGENTS.md` core rules | every session | ~650 tokens |
| Skill name + one-line description | every session, per installed skill | ~40 tokens each |
| `SKILL.md` body | only when the task matches | ~300-750 tokens |
| `references/*.md` | only when a skill says so | 0 until needed |

Install only the packs for your stack: `core + react + database` idles at about 1,300 tokens in total; all 52 skills about 2,600. Run `python3 scripts/validate.py .` for exact numbers (estimate = characters / 4).

## Quick start (any OS, Python 3 required)

```bash
git clone https://github.com/<you>/dev-skills-kit.git
cd dev-skills-kit

# see everything
python3 scripts/install.py --list

# install into your project (example: Next.js + Postgres, for Claude Code and everything that reads .agents)
python3 scripts/install.py --packs core,web,react,database --tools agents,claude \
  --instructions --templates --target /path/to/your-project
```

Then open the project in your tool, start a **new chat**, and type your task (or `/dev-discover` first in an existing repo). Restart the agent if skills are not listed.

`install.sh` and `install.ps1` are thin wrappers around the same script (the PowerShell one is untested).

## Packs

| Pack | Skills | Use for |
|---|---|---|
| `core` | dev-discover, dev-feature, dev-debug, dev-review, dev-test-gate, dev-security, dev-adr | any stack: the workflow skills |
| `mobile` | 16: mobile-discover/setup/architecture/feature/ui/data/security/test/debug/perf/review/release/native, flutter-dart, android-native, ios-native | Flutter and cross-platform mobile engineering |
| `android` | android-compose, android-architecture, android-gradle | native Kotlin / Compose |
| `ios` | swiftui, swift-concurrency, ios-data-release | native Swift / SwiftUI |
| `react-native` | react-native-core, expo, rn-performance, rn-native-modules | React Native + Expo |
| `web` | html-a11y, css-modern, javascript-modern, typescript, web-testing | any web project |
| `react` | react-core, react-data, vite, nextjs, react-frameworks | React, Vite, Next.js, TanStack Start, React Router |
| `node` | nodejs, express, api-design | Node.js / Express 5 APIs |
| `database` | sql-design, postgres, mysql, sqlite, firebase, supabase | schemas, queries, BaaS |

Install by pack (`--packs`) or by individual skill (`--skills nextjs,postgres`).

## Stack recipes

| Your project | Command (`--tools agents,claude` shown; swap for your tools) |
|---|---|
| Flutter app | `--packs core,mobile,database` |
| Native Android | `--packs core,android,database` (add `mobile` for shared mobile skills) |
| Native iOS | `--packs core,ios` |
| Expo / React Native | `--packs core,react-native,web,database` |
| Next.js + Supabase/Postgres | `--packs core,web,react,database` |
| Vite React SPA | `--packs core,web,react` |
| Express API + SQL | `--packs core,web,node,database` |
| Firebase backend | `--packs core,node,database` |

Starter project `AGENTS.md` per stack: [templates/agents/](templates/agents/) (copy one over the generated `AGENTS.md` and fill in the blanks).

## Set up your AI tool

Detailed guides: [docs/tools/](docs/tools/) · overview [docs/SETUP.md](docs/SETUP.md)

| Tool | Always-on file | Skills folder (project) | Skills folder (user) | Guide |
|---|---|---|---|---|
| Claude Code | `CLAUDE.md` (contains `@AGENTS.md`) | `.claude/skills/` | `~/.claude/skills/` | [claude-code](docs/tools/claude-code.md) |
| Codex | `AGENTS.md`, `~/.codex/AGENTS.md` | `.agents/skills/` | `~/.agents/skills/` | [codex](docs/tools/codex.md) |
| Cursor | `AGENTS.md` / `.cursor/rules/*.mdc` | `.agents/skills/`, `.cursor/skills/` | not verified | [cursor](docs/tools/cursor.md) |
| VS Code + Copilot | `AGENTS.md` / `.github/copilot-instructions.md` | `.github/skills/`, `.claude/skills/`, `.agents/skills/` | `~/.copilot/skills/`, `~/.agents/skills/` | [vscode-copilot](docs/tools/vscode-copilot.md) |
| Antigravity | `AGENTS.md` / `GEMINI.md`, `~/.gemini/AGENTS.md` | `.agents/skills/` | `~/.gemini/config/skills/` | [antigravity](docs/tools/antigravity.md) |
| Gemini CLI | `GEMINI.md` / `AGENTS.md` | `.gemini/skills/`, `.agents/skills/` | `~/.gemini/skills/`, `~/.agents/skills/` | [gemini-cli](docs/tools/gemini-cli.md) |
| Windsurf | `AGENTS.md`, `.windsurf/rules/` | `.windsurf/skills/` | not verified | [windsurf](docs/tools/windsurf.md) |

## Daily use (3 steps)

1. **New chat per task.** Existing repo? Start with `/dev-discover`.
2. **Paste a structured request**: [templates/feature-prompt.md](templates/feature-prompt.md). The agent loads the matching skill from its description; name a skill in your prompt ("use nextjs and postgres skills") to force it. Slash invocation (`/skill-name`) works in tools that support it (Claude Code, Antigravity; others differ).
3. **Review the plan, then the diff.** Ask for `/dev-review` before committing and `/dev-security` before release. Record decisions with `/dev-adr`.

More token tips: [docs/TOKEN-OPTIMIZATION.md](docs/TOKEN-OPTIMIZATION.md).

## Layout

```
AGENTS.md                 core rules (always on, ~650 tokens)
packs/<pack>/skills/<skill>/SKILL.md [+ references/*.md]
templates/                feature prompt, spec, plan, bug report, validation report, ADR, lints, tests
templates/agents/         starter AGENTS.md per stack
scripts/install.py        installer (+ install.sh / install.ps1 wrappers)
scripts/validate.py       frontmatter, size, link checks + token report (CI runs it)
docs/                     setup, per-tool guides, versions, token guide
```

## Keep it current

Versions move fast. Each versioned skill has a dated `references/versions.md`; run a refresh pass every release cycle, update the files, run the validator, bump `CHANGELOG.md`. Open an issue (template provided) when you spot stale content. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Publish this repo (maintainers)

```bash
git remote add origin https://github.com/<you>/dev-skills-kit.git
git push -u origin main
git tag v1.0.0 && git push --tags
```
Suggested GitHub topics: `agent-skills`, `agents-md`, `claude-code`, `codex`, `cursor`, `github-copilot`, `antigravity`, `flutter`, `react`, `nextjs`, `supabase`. Replace `<you>` above and the copyright line in `LICENSE` with your own details.

## What is not verified

Global (user-level) instruction-file locations for Cursor, Copilot, Gemini CLI and Windsurf; user-level skills paths for Cursor and Windsurf; `install.ps1` on Windows; foldable iPhone hardware; exact iOS 27 SDK deadline; React 19.3 stable status; React Native 0.89 release status. Details in [docs/VERSIONS.md](docs/VERSIONS.md).

## License

MIT, see [LICENSE](LICENSE).
