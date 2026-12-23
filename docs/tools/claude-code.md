# Claude Code (terminal, VS Code and JetBrains extensions, desktop, web)

**Reads:** `CLAUDE.md` (not `AGENTS.md`). The installer writes `CLAUDE.md` containing `@AGENTS.md`, which imports the shared file. On Windows use the import, not a symlink (symlinks need admin or Developer Mode). User-wide instructions: `~/.claude/CLAUDE.md`.
**Skills:** project `.claude/skills/<name>/SKILL.md`; user `~/.claude/skills/`.

## Install

```bash
python3 scripts/install.py --stacks react,nextjs,typescript --tools claude --instructions --target .
python3 scripts/install.py --scope global --tools claude --instructions      # common workflow skills for every project
```

Choose stacks from [`stacks/README.md`](../../stacks/README.md). The common workflow skills are added automatically.

## Verify

Open a **new** chat and ask: "Which skills are available in this project?" Then give a small task and check that a skill is loaded (most tools show it in the transcript).

## Use

Start `claude` in the project. Type `/` to list skills (e.g. `/dev-discover`) or just describe the task. `/context` shows what is loaded, `/memory` edits memory files.

## Notes

- Keep `CLAUDE.md` short: it loads every session. Put procedures in skills.
- Descriptions over about 1,500 characters are truncated in the skill listing; ours are 220 or less.
- Use hooks and permissions for must-never rules: prose instructions are guidance, not enforcement.
