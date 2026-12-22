# Claude Code

**Instructions:** Claude Code reads `CLAUDE.md`, not `AGENTS.md`. Create `CLAUDE.md` containing one line: `@AGENTS.md` (the installer does this with `--tools claude --instructions`). Add Claude-only notes below it. On Windows use the import, not a symlink (symlinks need admin or Developer Mode). User-wide instructions: `~/.claude/CLAUDE.md`.

**Skills:** `.claude/skills/<name>/SKILL.md` (project) or `~/.claude/skills/` (all projects).

```bash
python3 scripts/install.py --packs core,react,database --tools claude --instructions --target .
```

**Use:** start `claude` in the project; type `/` to see skills, e.g. `/dev-discover`; or just describe the task. Check what loaded with `/context`; edit memory with `/memory`.

**Tips:** keep CLAUDE.md short (it loads every session); descriptions over ~1,500 chars are truncated in the skill listing (ours are ≤220); use hooks/permissions, not prose, for must-never rules.
