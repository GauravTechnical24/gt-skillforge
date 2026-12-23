# Google Antigravity

**Reads:** `AGENTS.md` (or `GEMINI.md`) at the workspace root is always active, with no frontmatter. Global: `~/.gemini/AGENTS.md`. Rules in `.agents/rules/*.md` need a `trigger:` frontmatter (`always_on`, `model_decision`, `glob`, `manual`) or they are silently discarded; this kit uses `AGENTS.md` instead.
**Skills:** workspace `.agents/skills/<name>/SKILL.md`; global `~/.gemini/config/skills/`. The description is the trigger and skills also appear as `/<skill-name>`.

## Install

```bash
python3 scripts/install.py --stacks flutter,firebase --tools antigravity --instructions --target .
python3 scripts/install.py --scope global --tools antigravity --instructions
```

Choose stacks from [`stacks/README.md`](../../stacks/README.md). The common workflow skills are added automatically.

## Verify

Open a **new** chat and ask: "Which skills are available in this project?" Then give a small task and check that a skill is loaded (most tools show it in the transcript).

## Use

Open the folder, open the agent panel, type `/dev-discover` or describe the task.

## Notes

- `.agents` is a hidden folder: enable hidden files in your file explorer if it looks like the files are missing.
