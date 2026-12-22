# Cursor

**Instructions:** Cursor reads `AGENTS.md` (and `CLAUDE.md`) from the project root automatically. For scoped rules use `.cursor/rules/*.mdc` with frontmatter (`description`, `globs`, `alwaysApply`); plain `.md` files in that folder are ignored. User-wide rules: Cursor Settings → Rules.

**Skills:** loaded from `.agents/skills/` and `.cursor/skills/` in the project. User-level location: not verified, install per project.

```bash
python3 scripts/install.py --packs core,react,database --tools agents,cursor --instructions --target .
```
(`agents` alone is enough; `cursor` adds `.cursor/skills` as well.)

**Use:** Agent chat picks skills by description; type `/` or mention the skill name to force one. Ignore noise via `.cursorignore`.

**Optional:** if you want path-scoped Cursor-only rules, convert parts of AGENTS.md into `.mdc` files; do not duplicate content in both (double tokens).
