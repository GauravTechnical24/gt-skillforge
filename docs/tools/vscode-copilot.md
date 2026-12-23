# VS Code with GitHub Copilot

**Reads:** `AGENTS.md` (repo root) and/or `.github/copilot-instructions.md`; path-specific rules in `.github/instructions/*.instructions.md` with `applyTo` globs.
**Skills:** project `.github/skills/`, `.claude/skills/` or `.agents/skills/`; personal `~/.copilot/skills/`, `~/.claude/skills/` or `~/.agents/skills/`. The same format works in Copilot CLI and the cloud agent.

## Install

```bash
python3 scripts/install.py --stacks python,fastapi --tools agents,copilot --instructions --target .
python3 scripts/install.py --scope global --tools copilot                    # ~/.copilot/skills
```

Choose stacks from [`stacks/README.md`](../../stacks/README.md). The common workflow skills are added automatically.

## Verify

Open a **new** chat and ask: "Which skills are available in this project?" Then give a small task and check that a skill is loaded (most tools show it in the transcript).

## Use

Open Copilot Chat in Agent mode. Run **Chat: Open Customizations** from the Command Palette to see and manage skills, then mention the skill or let the description match.

## Notes

- Skills were experimental when introduced (VS Code 1.108, January 2026): check your version's docs if nothing loads.
- Other VS Code AI extensions (Claude Code, Codex, Cline and similar) have their own entries in this folder or in `other-tools.md`.
