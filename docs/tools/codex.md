# OpenAI Codex (CLI, IDE extension, app)

**Reads:** `~/.codex/AGENTS.md` (global; `AGENTS.override.md` wins if present) plus `AGENTS.md` at the repo root and in nested folders (closest wins). Combined instructions have a size cap: keep the file short or split it into nested files.
**Skills:** `.agents/skills/` in the repo (scanned from the working folder up to the repo root) and `~/.agents/skills/` for your user.

## Install

```bash
python3 scripts/install.py --stacks go,postgres --tools codex --instructions --target .
python3 scripts/install.py --scope global --tools codex --instructions      # writes ~/.codex/AGENTS.md only if absent
```

Choose stacks from [`stacks/README.md`](../../stacks/README.md). The common workflow skills are added automatically.

## Verify

Open a **new** chat and ask: "Which skills are available in this project?" Then give a small task and check that a skill is loaded (most tools show it in the transcript).

## Use

Describe the task, or name a skill explicitly (Codex uses `$skill-name` style mentions; check `/skills` or the docs for your version).

## Notes

- Skill metadata shares a limited part of the context window, so install only the stacks you need.
- Run `python3 scripts/install.py --list` to see the idle cost per skill.
