# Setup guide

## 1. Prerequisites
Python 3 (for the installer), Git, and one of the supported AI tools. Node/Flutter/etc. only for your own project.

## 2. Pick a scope

| Scope | Flag | Use when | Result |
|---|---|---|---|
| Project | `--scope project --target <dir>` (default) | the team shares one setup; commit the folders | skills live in the repo |
| User/global | `--scope global` | you want the skills in every repo on your machine | skills live in your home folder |

Start with **project scope** (shareable, reproducible). Use global only for a few skills you always want.

## 3. Install

```bash
python3 scripts/install.py --packs core,<stack packs> --tools <tools> --instructions --templates --target <project>
```

`--tools` values: `agents` (Codex, Gemini CLI, Copilot, Cursor, Antigravity read `.agents/skills`), `claude`, `antigravity`, `gemini`, `copilot`, `cursor`, `windsurf`, `codex`. Several can be combined; duplicate destinations are installed once.

- `--instructions` adds `AGENTS.md` (never overwrites), and for `claude` a `CLAUDE.md` containing `@AGENTS.md`.
- `--templates` copies prompt/ADR/test templates to `.ai/templates/`.
- `--dry-run` shows what would happen. `--uninstall` removes the same selection.
- Global scope with `--instructions` writes a global instruction file only for Codex (`~/.codex/AGENTS.md`), Claude Code (`~/.claude/CLAUDE.md`) and Antigravity (`~/.gemini/AGENTS.md`), and only if absent.

## 4. Customize `AGENTS.md`
Copy the matching file from `templates/agents/` over the generated `AGENTS.md`, or fill in the "Project specifics" block. Put real commands in it: agents follow commands they can run.

## 5. Verify
- Open a **new** chat. Ask: "which skills do you have available for this project?" or use the tool's skills UI (Claude Code: type `/` to list skills; VS Code: "Chat: Open Customizations").
- Ask for a small task and confirm the agent loads a skill (most tools show it in the transcript).

## 6. Update
Pull the repo, re-run the same install command (it replaces the kit's skill folders; your `AGENTS.md` is untouched). Your own skills with different names are never touched.

## 7. Troubleshooting
- Skill missing: restart the tool; check the folder in your tool's guide; frontmatter must start on line 1.
- Skill never triggers: mention it by name; make its description match your wording (edit the local copy).
- Too many tokens: install fewer packs; see TOKEN-OPTIMIZATION.md.
- Rules ignored: instructions are guidance, not enforcement. Enforce with hooks, permissions, linters and CI.
