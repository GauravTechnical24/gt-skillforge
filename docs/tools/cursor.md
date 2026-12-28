# Cursor

**Reads:** `AGENTS.md` (and `CLAUDE.md`) in the project root automatically. For scoped rules use `.cursor/rules/*.mdc` with frontmatter (`description`, `globs`, `alwaysApply`); plain `.md` files in that folder are ignored. User-wide rules: Cursor Settings, Rules.
**Skills:** loaded from `.agents/skills/` and `.cursor/skills/` in the project (confirmed by a Cursor staff reply on the forum, not an official docs page). User-level location: not verified, install per project.

## Install

```bash
python3 scripts/install.py --stacks react,vite,typescript --tools agents --instructions --target .
```

(`agents` alone is enough; add `cursor` to also write `.cursor/skills`.)

Choose stacks from [`stacks/README.md`](../../stacks/README.md). The common workflow skills are added automatically.

## Verify

Open a **new** chat and ask: "Which skills are available in this project?" Then give a small task and check that a skill is loaded (most tools show it in the transcript).

## Use

Agent chat picks skills by description; type `/` or mention the skill name to force one. Ignore noise with `.cursorignore`.

## Notes

- Do not duplicate content in both `AGENTS.md` and `.mdc` rules: it doubles the tokens.
- If Cursor ignores a skill, update Cursor and check Settings for the skills or rules toggles.
