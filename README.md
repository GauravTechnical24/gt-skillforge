<div align="center">

<img src="assets/gt-skillforge-banner.svg" alt="GT SkillForge — Modular AI coding skills for every stack and IDE" width="100%" />

<br/><br/>

[![License: MIT](https://img.shields.io/badge/license-MIT-2563EB.svg?style=flat-square)](LICENSE)
[![Node >=18](https://img.shields.io/badge/node-%E2%89%A518%20zero--deps-16A34A.svg?style=flat-square)](bin/cli.mjs)
[![Python 3](https://img.shields.io/badge/python-3.x%20stdlib-3776AB.svg?style=flat-square)](scripts/install.py)
[![Stacks](https://img.shields.io/badge/stacks-29-0891B2.svg?style=flat-square)](stacks/README.md)
[![Skills](https://img.shields.io/badge/skills-138-7C3AED.svg?style=flat-square)](stacks/README.md)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-10B981.svg?style=flat-square)](CONTRIBUTING.md)

**One skill kit for every AI coding IDE —**
`Claude Code` · `OpenAI Codex` · `Cursor` · `VS Code Copilot` · `Google Antigravity` · `Gemini CLI` · `Windsurf`

[⚡ Quick Start](#-quick-start) · [🧠 How It Works](#-how-it-works) · [🧱 29 Stacks](#-pick-your-stack-29-total) · [🛠 AI IDEs](#-works-with-your-ai-ide) · [📊 Token Cost](#-token-footprint-real-numbers) · [🌍 Contribute](#-join--contribute)

</div>

---

## ⚡ GT SkillForge in 10 Seconds

<table>
<tr>
<td width="33%" valign="top">

### 🎯 Stack-Smart
29 independent folders (`flutter`, `nextjs`, `fastapi`, `go`, `rust`, `postgres`…). Install **only** what your project actually uses.

</td>
<td width="33%" valign="top">

### 💸 Token-Friendly
Idle skills load **only** name + description (~40 tokens each). Full playbooks & deep references load **only** when a task matches.

</td>
<td width="33%" valign="top">

### 🔌 Zero-Friction Setup
Pick **`npx`** (no clone, no Python) **or** **`python3`** (no Node needed) **or** copy Markdown files directly. Zero third-party dependencies.

</td>
</tr>
</table>

<p align="center">
  <img src="assets/token-comparison.svg" alt="Without GT SkillForge vs With GT SkillForge token usage" width="100%" />
</p>

---

## 🧭 Setup Path (Visual Guide)

```mermaid
flowchart LR
    S(["🚀 Start"]) --> C{"What do you have?"}
    C -->|"Node >=18"| N["npx github:GauravTechnical24/gt-skillforge"]
    C -->|"Python 3"| P["git clone + python3 scripts/install.py"]
    C -->|"Neither"| M["Copy Markdown folders manually"]
    N --> D["Auto-detect & install<br/>--detect --auto"]
    P --> D
    M --> O["Open a NEW chat<br/>in your AI IDE"]
    D --> O
    O --> R(["✨ Type: dev-discover"])
```

---

## 🚀 Quick Start

### 🟢 Option A — Node.js / npm *(zero clone, zero Python)*

```bash
# 1. Detect your project's stacks (preview only)
npx github:GauravTechnical24/gt-skillforge --detect --target /path/to/your/project

# 2. Install detected stacks + AGENTS.md + templates
npx github:GauravTechnical24/gt-skillforge --detect --auto --tools agents,claude --instructions --templates --target /path/to/your/project
```

> Once published on npm, the command shrinks to: `npx gt-skillforge --detect --target .`

### 🔵 Option B — Python 3 *(no Node needed)*

```bash
# 1. Clone GT SkillForge
git clone https://github.com/GauravTechnical24/gt-skillforge.git && cd gt-skillforge

# 2. Detect your project's stacks (preview only)
python3 scripts/install.py --detect --target /path/to/your/project

# 3. Install suggested stacks + AGENTS.md + templates
python3 scripts/install.py --stacks python,fastapi,postgres --tools agents,claude --instructions --templates --target /path/to/your/project
```

> **Shell shortcuts:** `./install.sh` (macOS/Linux) · `.\install.ps1` (Windows — untested, run `--dry-run` first) · Always add `--dry-run` if you want to preview changes first. Nothing existing in `AGENTS.md` or `CLAUDE.md` is ever overwritten.

<details>
<summary><b>🟡 Option C — Manual copy (no Python, no Node)</b></summary>

1. Copy `common/skills/*` and `stacks/<your-stack>/skills/*` into your tool's skills folder (e.g. `.agents/skills/` or `.claude/skills/`).
2. Copy `common/AGENTS.md` to your project root as `AGENTS.md` (and optionally append `stacks/<your-stack>/AGENTS.md`).
3. *(Claude Code only)* Create `CLAUDE.md` containing one line: `@AGENTS.md`.

</details>

---

## 🧠 How It Works

Every **GT SkillForge** install follows a 3-layer progressive disclosure model:

```mermaid
flowchart TD
    L1["<b>Layer 1 — Always On</b><br/>AGENTS.md (~655 tok core + ≤300 tok/stack)"]
    L2["<b>Layer 2 — Lightweight Index</b><br/>Skill names &amp; descriptions (~40 tok each)"]
    L3["<b>Layer 3 — On-Demand Playbook</b><br/>SKILL.md (≤150 lines) + references/*.md"]

    L1 --> L2
    L2 -->|"Task matches description"| L3
```

Plus **7 built-in workflow skills** (included automatically unless `--no-common`):

| Skill | When to trigger it |
|---|---|
| `dev-discover` | Mapping an unfamiliar repo before making changes |
| `dev-feature` | Planning and building a feature as a clean vertical slice |
| `dev-debug` | Reproducing, isolating, and fixing bugs systematically |
| `dev-review` | Reviewing diffs for bugs, edge cases, and regressions |
| `dev-test-gate` | Running the narrowest-to-broadest checks before merging |
| `dev-security` | Auditing auth, secrets, inputs, and injection risks |
| `dev-adr` | Recording important architecture decisions in `docs/adr/` |

---

## 🔄 Your Daily Vibe Coding Loop

```mermaid
flowchart LR
    A["1. Discover<br/><code>dev-discover</code>"] --> B["2. Build<br/><code>dev-feature</code>"]
    B --> C["3. Verify<br/><code>dev-test-gate</code>"]
    C --> D["4. Review<br/><code>dev-review</code><br/><code>dev-security</code>"]
    D --> E["5. Remember<br/><code>dev-adr</code>"]
```

1. **Once per project:** fill the `Project specifics` line at the bottom of `AGENTS.md` with your real build/test/lint commands.
2. **Every task:** open a **new short chat** — one feature or bug per conversation keeps tokens low.
3. **Reusable prompts & specs:** pass `--templates` to copy ready-made templates to `.ai/templates/`.

---

## 🧱 Pick Your Stack (29 Total)

Browse every skill, version date, and example prompt in **[stacks/README.md](stacks/README.md)**.

| Category | Available `--stacks` |
|---|---|
| 📱 **Mobile** | `flutter` · `android` · `ios` · `react-native` |
| 🎨 **Web front end** | `html-css` · `react` · `nextjs` · `vite` |
| ⚙️ **Backend & frameworks** | `express` · `fastapi` · `django` · `spring-boot` · `laravel` |
| 💻 **Languages & runtimes** | `javascript` · `typescript` · `node` · `python` · `go` · `rust` · `java` · `kotlin` · `dotnet` · `php` |
| 🗄️ **Databases & BaaS** | `sql` · `postgres` · `mysql` · `sqlite` · `firebase` · `supabase` |

<details>
<summary><b>🔥 Popular combo recipes (click to expand)</b></summary>

| Building a… | `--stacks` flag |
|---|---|
| Flutter mobile app | `flutter,firebase` or `flutter,supabase` |
| Native Android app | `android,kotlin` |
| Native iOS app | `ios` |
| React Native / Expo app | `react-native,typescript` |
| Next.js full-stack app | `nextjs,react,typescript,supabase` *(or `postgres`)* |
| React SPA with Vite | `vite,react,typescript` |
| Static website | `html-css,javascript` |
| Node + Express API | `express,node,typescript,postgres` |
| Python FastAPI service | `python,fastapi,postgres` |
| Django web app | `python,django,postgres` |
| Go microservice | `go,postgres` |
| Rust service | `rust,postgres` |
| Java Spring Boot API | `java,spring-boot,postgres` |
| Kotlin Ktor server | `kotlin` |
| .NET Web API | `dotnet,postgres` |
| PHP / Laravel app | `php,laravel,mysql` |

Want just 1 or 2 skills? Use `--skills nextjs,postgres-ops --no-common`.

</details>

---

## 🛠 Works With Your AI IDE

Pass one or more `--tools` flags (duplicate destinations like `agents,codex` are written only once):

| AI Tool / IDE | Project skills path | Instructions file | `--tools` | Setup Guide |
|---|---|---|---|---|
| **Claude Code** | `.claude/skills` | `CLAUDE.md` (`@AGENTS.md`) | `claude` | [Open →](docs/tools/claude-code.md) |
| **OpenAI Codex** | `.agents/skills` | `AGENTS.md` | `codex` / `agents` | [Open →](docs/tools/codex.md) |
| **Cursor** | `.agents/skills`, `.cursor/skills` | `AGENTS.md` | `agents` *(+`cursor`)* | [Open →](docs/tools/cursor.md) |
| **VS Code + Copilot** | `.github/skills`, `.agents/skills` | `AGENTS.md` | `agents,copilot` | [Open →](docs/tools/vscode-copilot.md) |
| **Google Antigravity** | `.agents/skills` | `AGENTS.md` / `GEMINI.md` | `antigravity` | [Open →](docs/tools/antigravity.md) |
| **Gemini CLI** | `.gemini/skills`, `.agents/skills` | `GEMINI.md` | `agents` / `gemini` | [Open →](docs/tools/gemini-cli.md) |
| **Windsurf** | `.windsurf/skills` | `AGENTS.md` | `windsurf` | [Open →](docs/tools/windsurf.md) |
| **Any other IDE** | see tool docs | `AGENTS.md` | `agents` | [Open →](docs/tools/other-tools.md) |

Add `--scope global` to install across all projects on your machine *(Cursor & Windsurf have no verified user-level skill path — install per project)*. Full walkthrough: **[docs/SETUP.md](docs/SETUP.md)**.

---

## 📊 Token Footprint (Real Numbers)

Measured directly with `python3 scripts/validate.py .` (`characters / 4`):

| Stack Combination | Skills | Idle Bar | Idle Tokens | `AGENTS.md` |
|---|---:|---|---:|---:|
| Go + Postgres | 13 | `███░░░░░░░` | ~505 | ~851 |
| Laravel + MySQL | 14 | `███░░░░░░░` | ~554 | ~952 |
| FastAPI + Postgres | 15 | `███░░░░░░░` | ~592 | ~981 |
| Spring Boot + Java + Postgres | 16 | `████░░░░░░` | ~662 | ~969 |
| Express + Node + TS + Postgres | 17 | `████░░░░░░` | ~687 | ~1,051 |
| Next.js + React + TS + Supabase | 24 | `██████░░░░` | ~1,072 | ~1,163 |
| Flutter + Firebase *(34 Flutter skills)* | 42 | `██████████` | ~1,767 | ~970 |
| **All 29 stacks + common** | **138** | *(install only yours!)* | **~6,137** | *n/a* |

A matched `SKILL.md` adds ~300–900 tokens only when triggered. More tips: **[docs/TOKEN-OPTIMIZATION.md](docs/TOKEN-OPTIMIZATION.md)**.

---

## 🤝 Official Companion Skills

Pair **GT SkillForge**'s workflow & review rules with official API skills straight from framework teams:

| Stack | Official Source |
|---|---|
| Flutter / Dart | [docs.flutter.dev/ai/agent-skills](https://docs.flutter.dev/ai/agent-skills) · `npx skills add flutter/agent-plugins --skill '*' --agent universal --yes` |
| Expo / React Native | [docs.expo.dev/skills](https://docs.expo.dev/skills/) · `npx skills add expo/skills` |
| Supabase | [supabase.com/docs/guides/getting-started/ai-skills](https://supabase.com/docs/guides/getting-started/ai-skills) · `npx skills add supabase/agent-skills` |
| Android | [developer.android.com/tools/agents/android-skills](https://developer.android.com/tools/agents/android-skills) · `android skills add <name>` |

---

## 📦 Inside the Box

```text
gt-skillforge/
├── assets/                       # Brand banner & visual diagrams
├── bin/cli.mjs                   # Zero-dependency Node.js / npx CLI (Node >=18)
├── package.json                  # Enables npx github:... & npm publishing
├── common/
│   ├── AGENTS.md                 # Core engineering rules (~655 tokens)
│   ├── skills/                   # 7 universal workflow skills
│   └── templates/                # Prompt, spec, plan, bug report & ADR templates
├── stacks/<name>/                # 29 self-contained language/framework stacks
│   ├── stack.json                # Metadata, versions checked, sources & prompts
│   ├── AGENTS.md                 # Stack-specific rules (≤300 tokens)
│   ├── README.md                 # Auto-generated by scripts/gen_docs.py
│   └── skills/<skill>/SKILL.md   # ≤150 lines (+ optional references/*.md)
├── docs/                         # SETUP, VERSIONS, TOKEN-OPTIMIZATION & tool guides
├── scripts/                      # install.py, validate.py, gen_docs.py, new_stack.py
└── .github/                      # CI (Python + Node LTS) & issue/PR templates
```

---

## 🌍 Join & Contribute

Help make **GT SkillForge** sharper for every developer!

```mermaid
flowchart LR
    F["1. Fork & Branch"] --> E["2. Add / Update Skill"]
    E --> V["3. Run gen_docs.py<br/>&amp; validate.py"]
    V --> PR["4. Open PR<br/>(CI checks automatically)"]
```

```bash
# Scaffold a brand-new stack in one command
python3 scripts/new_stack.py svelte --category frontend --title "Svelte"

# Regenerate docs & run all checks before opening a PR
python3 scripts/gen_docs.py && python3 scripts/validate.py .
```

- Read the quality bar in **[CONTRIBUTING.md](CONTRIBUTING.md)**
- Report issues or pitch ideas: **[Bug Report](.github/ISSUE_TEMPLATE/bug-report.md)** · **[Outdated Skill](.github/ISSUE_TEMPLATE/outdated-skill.md)** · **[New Stack / Tool](.github/ISSUE_TEMPLATE/new-stack.md)**
- Every PR runs automated checks (Python validator + Python & Node LTS smoke tests) via [.github/workflows/validate.yml](.github/workflows/validate.yml)

---

## ⚠️ Honest Limits

- **Guidance, not enforcement.** Pair these skills with linters, tests, hooks, permissions, and CI.
- **Versions move fast.** Dates and official sources live in [docs/VERSIONS.md](docs/VERSIONS.md); double-check items marked `verify`.
- **Platform notes.** Core flows are tested on Linux/macOS and CI runs Python + Node LTS. Windows (`install.ps1`) and certain global paths (Cursor, Windsurf, Antigravity global `AGENTS.md`) need confirmation on your exact tool version.
- **Team rollouts.** Have a stack owner skim installed skills before standardizing across a team.

<div align="center">

---

### **⚡ GT SkillForge**
*Built for fast, clean, token-smart vibe coding across every AI IDE.*

MIT License · Free to use, fork, customize, and share · **[Give it a ⭐ on GitHub!](https://github.com/GauravTechnical24/gt-skillforge)**

</div>
