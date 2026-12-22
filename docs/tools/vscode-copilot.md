# VS Code + GitHub Copilot

**Instructions:** `AGENTS.md` (repo root) and/or `.github/copilot-instructions.md`; path-specific: `.github/instructions/*.instructions.md` with `applyTo` globs.

**Skills:** project `.github/skills/`, `.claude/skills/` or `.agents/skills/`; personal `~/.copilot/skills/`, `~/.claude/skills/` or `~/.agents/skills/`. Same format works in Copilot CLI, the cloud agent, and (experimental) Codex integration.

```bash
python3 scripts/install.py --packs core,web,react --tools agents,copilot --instructions --target .
```

**Use:** open Copilot Chat in Agent mode; run **Chat: Open Customizations** from the Command Palette to see/manage skills; mention the skill or let the description match. Skills support was experimental when introduced (VS Code 1.108, Jan 2026): check your version's docs.
