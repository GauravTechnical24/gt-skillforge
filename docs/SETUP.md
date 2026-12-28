# Setup guide

## 1. Prerequisites
Either **Node.js ≥18** (for `npx`) **or Python 3** (for `scripts/install.py`), plus one or more supported AI tools. Git is only needed if you clone the repo. Your own language toolchains (Node, Flutter, Go, ...) are only needed for your project.

## 2. Run via npm/npx **or** clone for Python

**Option A — npm / npx (no clone, no Python):**
```bash
npx github:GauravTechnical24/gt-skillforge --list
npx github:GauravTechnical24/gt-skillforge --detect --target /path/to/project
```

**Option B — Python 3:**
```bash
git clone https://github.com/GauravTechnical24/gt-skillforge.git
cd gt-skillforge
python3 scripts/install.py --list          # all stacks and skills with token estimates
```

Both CLIs accept the exact same flags below.

## 3. Choose a scope

| Scope | Flag | Use when | Result |
|---|---|---|---|
| Project | `--scope project --target <dir>` (default) | the team shares one setup; commit the folders | skills live in the repo |
| User/global | `--scope global` | you want a few skills in every repo on your machine | skills live in your home folder |

Start with **project scope** (shareable and reproducible). Use global only for the common workflow skills.

## 4. Pick stacks
Let the installer suggest them:
```bash
python3 scripts/install.py --detect --target /path/to/project
```
or choose from [stacks/README.md](../stacks/README.md). Each stack is independent. Common workflow skills are added automatically (`--no-common` to skip).

## 5. Install
```bash
python3 scripts/install.py --stacks <a,b,c> --tools <tools> --instructions --templates --target <project>
```

`--tools` values: `agents` (Codex, Gemini CLI, Copilot, Cursor and Antigravity read `.agents/skills`), `claude`, `antigravity`, `gemini`, `copilot`, `cursor`, `windsurf`, `codex`. Combine as needed.

- `--instructions` creates `AGENTS.md` (core rules plus a short section per chosen stack; never overwrites) and, with `claude`, a `CLAUDE.md` containing `@AGENTS.md`.
- `--templates` copies prompt, spec, ADR and test templates to `.ai/templates/` (and a stack's own templates, e.g. Flutter, to `.ai/templates/<stack>/`).
- `--dry-run` previews everything. `--uninstall` removes the same selection.
- `--detect --auto` detects stacks and installs them in one go.
- Global scope with `--instructions` writes a user-wide file only for Codex (`~/.codex/AGENTS.md`), Claude Code (`~/.claude/CLAUDE.md`) and Antigravity (`~/.gemini/AGENTS.md`), and only if absent.

## 6. Fill in project specifics
Open `AGENTS.md` and complete the "Project specifics" block: package manager, run/test/build commands, architecture notes and no-go areas. Agents follow commands they can run.

## 7. Verify
Open a **new** chat. Ask "which skills are available for this project?" (Claude Code: type `/`; VS Code: **Chat: Open Customizations**). Then give a small task and check that a skill loads.

## 8. Update
Pull the repo and re-run the same install command: it replaces the kit's skill folders; your `AGENTS.md` and your own skills (other names) are untouched.

## 9. Troubleshooting
- **Skill missing:** restart the tool; check the folder against your tool's guide; frontmatter must start on line 1; `.agents/` is a hidden folder.
- **Skill never triggers:** mention it by name; adjust its description in your local copy to match your wording.
- **Too many tokens:** install fewer stacks or single skills; see [TOKEN-OPTIMIZATION.md](TOKEN-OPTIMIZATION.md).
- **Rules ignored:** instructions are guidance. Enforce with hooks, permissions, linters and CI.
- **Windows:** use `py -3 scripts/install.py ...`. The PowerShell wrapper is untested.
