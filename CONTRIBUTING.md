# Contributing

Skills here are small, accurate, and cheap in tokens. Please keep them that way.

## Add or update a skill

1. Pick the pack: `packs/<pack>/skills/<skill-name>/SKILL.md` (new pack = new folder under `packs/`).
2. Frontmatter (starts on line 1):
   ```yaml
   ---
   name: skill-name            # lowercase, digits, hyphens; equals the folder name; unique across all packs
   description: Use when ...   # starts with "Use", <=220 chars; this is the trigger text, make it match how people phrase tasks
   ---
   ```
3. Body ≤150 lines: imperative rules, checklists, small tables. No tutorials, no long code dumps.
4. Detail that is only sometimes needed goes in `references/<topic>.md`, mentioned by exact path in SKILL.md (`references/topic.md`). Cross-skill paths: `other-skill/references/topic.md`.
5. Version-sensitive facts need a date and a source in `references/versions.md` (and a line in `docs/VERSIONS.md`). Mark anything you could not verify as "verify".
6. Run `python3 scripts/validate.py .`: it must exit 0.

## Quality bar

- Verified against official docs or release notes; cite the source in the versions file.
- Prefer rules the agent can act on ("do X, never Y") to explanations.
- No secrets, tokens or personal data. No marketing language.
- Don't duplicate another skill: link to it by name instead.

## Pull requests

Describe what changed, which sources you checked, and paste the validator output. Small PRs are reviewed faster.
