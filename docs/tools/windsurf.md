# Windsurf (Cascade)

**Reads:** `AGENTS.md` is discovered automatically: root means always on, a subdirectory means scoped to that directory. Rules live in `.windsurf/rules/*.md` (newer docs also mention `.devin/rules/`) with activation modes (always on, glob, model decision, manual). Windsurf limits the combined size of active rules (reported as about 12,000 characters): keep `AGENTS.md` short.
**Skills:** `.windsurf/skills/<name>/SKILL.md` (path taken from secondary sources; confirm in Windsurf's Skills docs). User-level location: not verified.

## Install

```bash
python3 scripts/install.py --stacks react,typescript --tools windsurf --instructions --target .
```

(No verified user-level path: install per project.)

Choose stacks from [`stacks/README.md`](../../stacks/README.md). The common workflow skills are added automatically.

## Verify

Open a **new** chat and ask: "Which skills are available in this project?" Then give a small task and check that a skill is loaded (most tools show it in the transcript).

## Use

Open the project in Windsurf and describe the task in Cascade; check the Customizations panel for the loaded skills and rules.

## Notes

- If skills do not show up, copy them to `.agents/skills` as well (`--tools agents,windsurf`) and compare with the current Windsurf docs.
