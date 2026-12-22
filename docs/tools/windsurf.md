# Windsurf (Cascade)

**Instructions:** `AGENTS.md` is discovered automatically: root = always-on, subdirectory = scoped to that directory. Rules live in `.windsurf/rules/*.md` (newer docs also mention `.devin/rules/`) with activation modes (always on, glob, model decision, manual). Windsurf limits the combined size of active rules (reported as ~12,000 characters): keep AGENTS.md short.

**Skills:** `.windsurf/skills/<name>/SKILL.md` (path taken from secondary sources; confirm in Windsurf's Skills docs). User-level location not verified.

```bash
python3 scripts/install.py --packs core,react --tools windsurf --instructions --target .
```
