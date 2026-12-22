# Gemini CLI

**Skills:** workspace `.gemini/skills/` or `.agents/skills/` (`.agents` wins in the same tier); user `~/.gemini/skills/` or `~/.agents/skills/`.

**Instructions:** Gemini CLI's context file is `GEMINI.md` (also configurable to read `AGENTS.md`: check your version's settings; not verified here). Safe approach: keep `AGENTS.md` and add a `GEMINI.md` containing the same core text or the tool's import syntax per its docs.

```bash
python3 scripts/install.py --packs core,node,database --tools agents --target .
```
