# OpenAI Codex (CLI, IDE extension, app)

**Instructions:** `~/.codex/AGENTS.md` (global; `AGENTS.override.md` wins if present) and `AGENTS.md` at the repo root and in nested folders (closest wins). There is a size cap on combined instructions; keep the file short or split into nested files.

**Skills:** `.agents/skills/` in the repo (scanned from cwd up to the repo root) and `~/.agents/skills/` for your user.

```bash
python3 scripts/install.py --packs core,node,database --tools codex --instructions --target .
python3 scripts/install.py --scope global --packs core --tools codex --instructions   # user-wide
```

**Use:** describe the task, or invoke a skill explicitly (Codex uses `$skill-name` style mentions; check `/skills` or the docs for your version). Skill metadata shares a limited budget of the context window, so install only the packs you need.
