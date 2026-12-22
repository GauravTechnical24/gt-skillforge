# Google Antigravity

**Instructions:** `AGENTS.md` (or `GEMINI.md`) at the workspace root is always active (no frontmatter). Global: `~/.gemini/AGENTS.md`. Rules in `.agents/rules/*.md` need frontmatter `trigger: always_on | model_decision | glob | manual` or they are silently discarded; this kit uses AGENTS.md instead.

**Skills:** workspace `.agents/skills/<name>/SKILL.md`; global `~/.gemini/config/skills/`. The description is the trigger; skills also appear as `/<skill-name>`.

```bash
python3 scripts/install.py --packs core,mobile --tools antigravity --instructions --target .
python3 scripts/install.py --scope global --packs core --tools antigravity --instructions
```

**Use:** open the folder, open the agent panel, type `/dev-discover` or describe the task. Hidden folders (`.agents`) may not show in your file explorer: enable hidden files.
