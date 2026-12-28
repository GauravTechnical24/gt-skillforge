<div align="center">

<!-- Rename "dev-skills-kit" & "<you>" below once you pick your final GT brand name and GitHub repo URL -->
# ⚡ dev-skills-kit

**Modular instructions and skills that teach any AI coding agent how to build with *your* stack — without burning tokens.**

Works with **Claude Code · OpenAI Codex · Cursor · VS Code Copilot · Google Antigravity · Gemini CLI · Windsurf · and any `AGENTS.md`-compatible IDE**

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3](https://img.shields.io/badge/python-3.x%20stdlib-3776AB.svg)](scripts/install.py)
[![Stacks](https://img.shields.io/badge/stacks-29-16a34a.svg)](stacks/README.md)
[![Skills](https://img.shields.io/badge/skills-138-7c3aed.svg)](stacks/README.md)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

[Quick Start](#-quick-start-3-steps) · [Stacks](#-browse-all-29-stacks) · [AI Tools](#-set-up-your-ai-tool) · [Token Cost](#-token-cost-live-estimates) · [Contributing](#-contributing)

</div>

---

## ✨ Why use this for vibe coding?

Generic prompts waste tokens and produce outdated boilerplate. Dumping a huge rules file into every chat slows down the model and blows up your context window.

- **One folder per stack.** Every language, framework, and database lives independently in `stacks/<name>/`. Install only what your project uses.
- **Shared workflow core.** `common/` gives you 7 universal engineering skills (`discover`, `feature`, `debug`, `review`, `test-gate`, `security`, `adr`) and a compact `AGENTS.md`.
- **Cheap by design (progressive disclosure).** Idle skills load *only* name + description (~40 tokens each). Full instructions load only when a task matches; deep references load only when needed.
- **Zero-dependency installer.** Pure Python 3 standard library. Auto-detects your stack (including shallow monorepos), previews changes with `--dry-run`, and never overwrites your existing `AGENTS.md`.
- **Version-checked & CI-validated.** 29 stacks and 138 skills checked against official release pages (snapshot: 2026-12-22; see [docs/VERSIONS.md](docs/VERSIONS.md)).

## 🧠 How it works

```mermaid
flowchart LR
    A["AGENTS.md<br/>(always on, ~655 tok)"] --> B["Skill index<br/>(name + description only)"]
    B -->|"Task matches"| C["SKILL.md body<br/>(&le;150 lines, loaded once)"]
    C -->|"Deep dive needed"| D["references/*.md<br/>(loaded on demand)"]
```

You get senior-level checklists, version-accurate guardrails, and review gates — while keeping idle context tiny.

---

## 🚀 Quick start (3 steps)

**Prerequisite:** Python 3 (macOS, Linux, or Windows — no `pip install` required).

```bash
# 1. Clone the kit
git clone https://github.com/<you>/dev-skills-kit.git && cd dev-skills-kit

# 2. Auto-detect your project's stacks (preview only)
python3 scripts/install.py --detect --target /path/to/your/project

# 3. Install the suggested stacks + instructions + templates
python3 scripts/install.py --stacks python,fastapi,postgres --tools agents,claude --instructions --templates --target /path/to/your/project
```

> **Shortcut:** Use `./install.sh` (macOS/Linux) or `.\install.ps1` (Windows PowerShell — untested, run `--dry-run` first). Add `--detect --auto` to detect and install in one command, or `--dry-run` to preview every file first.

Then open a **new chat** in your AI IDE and try:

```text
Use dev-discover to map this project
```

---

## 🧩 Browse all 29 stacks

Full breakdown with skills, versions, and prompt examples: **[stacks/README.md](stacks/README.md)**

| Category | Stacks |
|---|---|
| **Mobile** | `flutter` · `android` · `ios` · `react-native` |
| **Web front end** | `html-css` · `react` · `nextjs` · `vite` |
| **Backend & frameworks** | `express` · `fastapi` · `django` · `spring-boot` · `laravel` |
| **Languages & runtimes** | `javascript` · `typescript` · `node` · `python` · `go` · `rust` · `java` · `kotlin` · `dotnet` · `php` |
| **Databases & BaaS** | `sql` · `postgres` · `mysql` · `sqlite` · `firebase` · `supabase` |

<details>
<summary><b>Common combinations (click to expand)</b></summary>

| I am building... | `--stacks` |
|---|---|
| Flutter app | `flutter,firebase` or `flutter,supabase` |
| Native Android | `android,kotlin` |
| Native iOS | `ios` |
| React Native / Expo | `react-native,typescript` |
| Next.js app | `nextjs,react,typescript,supabase` (or `postgres`) |
| React SPA with Vite | `vite,react,typescript` |
| Static website | `html-css,javascript` |
| Node API with Express | `express,node,typescript,postgres` |
| Python API | `python,fastapi,postgres` |
| Django site | `python,django,postgres` |
| Go service | `go,postgres` |
| Rust service | `rust,postgres` |
| Java Spring Boot service | `java,spring-boot,postgres` |
| Kotlin server (Ktor) | `kotlin` |
| .NET web API | `dotnet,postgres` |
| PHP / Laravel app | `php,laravel,mysql` |

Need surgical control? Install individual skills with `--skills nextjs,postgres-ops --no-common`.

</details>

---

## 🛠 Set up your AI tool

Pick your tool, run `--tools <flag>`, then open a **new** chat. Combine multiple tools on the same repo (e.g. `--tools agents,claude,copilot`); shared folders are installed once.

| AI Tool / IDE | Skills folder (project) | Instructions file | `--tools` flag | Guide |
|---|---|---|---|---|
| **Claude Code** | `.claude/skills` | `CLAUDE.md` (`@AGENTS.md`) | `claude` | [guide](docs/tools/claude-code.md) |
| **OpenAI Codex** | `.agents/skills` | `AGENTS.md` | `codex` or `agents` | [guide](docs/tools/codex.md) |
| **Cursor** | `.agents/skills`, `.cursor/skills` | `AGENTS.md` | `agents` (+ `cursor`) | [guide](docs/tools/cursor.md) |
| **VS Code + Copilot** | `.github/skills`, `.agents/skills` | `AGENTS.md` | `agents,copilot` | [guide](docs/tools/vscode-copilot.md) |
| **Google Antigravity** | `.agents/skills` | `AGENTS.md` / `GEMINI.md` | `antigravity` | [guide](docs/tools/antigravity.md) |
| **Gemini CLI** | `.gemini/skills`, `.agents/skills` | `GEMINI.md` | `agents` or `gemini` | [guide](docs/tools/gemini-cli.md) |
| **Windsurf** | `.windsurf/skills` | `AGENTS.md` | `windsurf` | [guide](docs/tools/windsurf.md) |
| **Other tools** | see tool docs | `AGENTS.md` | `agents` | [guide](docs/tools/other-tools.md) |

Add `--scope global` to install across all projects on your machine (Cursor and Windsurf have no verified global skill path, so install those per project). Full walkthrough: [docs/SETUP.md](docs/SETUP.md).

---

## 🔁 Day-to-day vibe coding workflow

1. **Once per project:** run the installer and fill the `Project specifics` line at the bottom of `AGENTS.md` (build, test, lint commands).
2. **Start in a repo:** `Use dev-discover to map this project`
3. **Build features cleanly:** `Use dev-feature to add password reset` (plans first if >3 files, new dependency, or schema/API change).
4. **Ship safely:** `dev-review`, `dev-test-gate`, `dev-security`.
5. **Keep chats short:** one task per conversation; record lasting decisions with `dev-adr` (`docs/adr/`).

Reusable prompt, spec, plan, bug report, and ADR templates live in `common/templates/` (copied to `.ai/templates/` when you pass `--templates`).

---

## 📊 Token cost (live estimates)

Estimates use `characters / 4`, measured directly with `python3 scripts/validate.py .`:

| Setup | Installed skills | Skills idle | Always-on `AGENTS.md` |
|---|---:|---:|---:|
| Go service + Postgres | 13 | ~505 | ~851 |
| Laravel + MySQL | 14 | ~554 | ~952 |
| FastAPI + Postgres | 15 | ~592 | ~981 |
| Spring Boot + Java + Postgres | 16 | ~662 | ~969 |
| Express + Node + TypeScript + Postgres | 17 | ~687 | ~1,051 |
| Next.js + React + TypeScript + Supabase | 24 | ~1,072 | ~1,163 |
| Flutter + Firebase (34 Flutter skills) | 42 | ~1,767 | ~970 |
| All 29 stacks + common | 138 | ~6,137 | n/a |

A matched `SKILL.md` body adds ~300–900 tokens only when needed. More habits: [docs/TOKEN-OPTIMIZATION.md](docs/TOKEN-OPTIMIZATION.md).

---

## 📦 Repository layout

```text
dev-skills-kit/
├── common/
│   ├── AGENTS.md                 # Core engineering rules (~655 tokens)
│   ├── skills/                   # 7 universal workflow skills
│   └── templates/                # Prompt, spec, plan, bug report, ADR templates
├── stacks/<name>/                # 29 self-contained language/framework stacks
│   ├── stack.json                # Metadata, versions checked, sources, prompts
│   ├── AGENTS.md                 # Stack-specific rules (≤300 tokens)
│   ├── README.md                 # Auto-generated by scripts/gen_docs.py
│   └── skills/<skill>/SKILL.md   # ≤150 lines (+ optional references/*.md)
├── docs/                         # SETUP, VERSIONS, TOKEN-OPTIMIZATION, tools/*.md
├── scripts/                      # install.py, validate.py, gen_docs.py, new_stack.py
├── install.sh / install.ps1      # Thin shell / PowerShell wrappers
└── .github/                      # CI validation workflow + issue/PR templates
```

---

## 🤝 Official companion skills

Several framework teams publish their own official skills. Use them alongside this kit for deep version-specific API detail while keeping this kit's workflow, review, and token guardrails:

| Stack | Official source |
|---|---|
| Flutter / Dart | [docs.flutter.dev/ai/agent-skills](https://docs.flutter.dev/ai/agent-skills) (`npx skills add flutter/agent-plugins --skill '*' --agent universal --yes`) |
| Expo / React Native | [docs.expo.dev/skills](https://docs.expo.dev/skills/) (`npx skills add expo/skills`) |
| Supabase | [supabase.com/docs/guides/getting-started/ai-skills](https://supabase.com/docs/guides/getting-started/ai-skills) (`npx skills add supabase/agent-skills`) |
| Android | [developer.android.com/tools/agents/android-skills](https://developer.android.com/tools/agents/android-skills) (`android skills add <name>`) |

---

## 🌍 Contributing

Contributions are warmly welcome — whether it's fixing an outdated version, adding a new language/framework, or documenting another AI IDE!

```bash
# Scaffold a brand-new stack
python3 scripts/new_stack.py svelte --category frontend --title "Svelte"

# Regenerate READMEs and run all checks (must exit 0)
python3 scripts/gen_docs.py && python3 scripts/validate.py .
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the quality bar and rules, or open an issue using our [Bug Report](.github/ISSUE_TEMPLATE/bug-report.md), [Outdated Skill](.github/ISSUE_TEMPLATE/outdated-skill.md), or [New Stack / Tool](.github/ISSUE_TEMPLATE/new-stack.md) templates.

Every PR is automatically checked by GitHub Actions (`.github/workflows/validate.yml`).

---

## ⚠️ Honest limits

- **Guidance, not enforcement.** Enforce hard security/quality rules with hooks, permissions, linters, tests, and CI.
- **Versions evolve fast.** Dates and official sources are recorded in [docs/VERSIONS.md](docs/VERSIONS.md); double-check anything marked `verify`.
- **Platform testing.** Tested on Linux and macOS. Windows (`install.ps1`) and some global tool paths (Cursor, Windsurf, Antigravity global `AGENTS.md`) are not fully verified across versions — see individual tool guides.
- **Review before team rollout.** Have a stack owner skim installed skills before standardizing a team on them.

## 📄 License

MIT — see [LICENSE](LICENSE). Free to use, fork, customize, and share.
