# Contributing

Skills here are small, accurate and cheap in tokens. Please keep them that way.

## Layout rule
Each language or framework is a self-contained folder: `stacks/<name>/`. A stack may name only its own skills and the `common/` skills. Shared workflow content belongs in `common/`. The validator enforces this.

## Add a new stack
```bash
python3 scripts/new_stack.py kotlin-multiplatform --category language --title "Kotlin Multiplatform"
```
Fill in `stack.json` (title, summary, versions with dates, sources, prompts), `AGENTS.md` (under 300 tokens) and the skills. Then:
```bash
python3 scripts/gen_docs.py        # regenerates stacks/<name>/README.md and stacks/README.md
python3 scripts/validate.py .      # must exit 0
```
Also add the stack to the detection table in `scripts/install.py` if it has an obvious project file, and to the README tables.

## Add or update a skill
1. Path: `stacks/<stack>/skills/<skill-name>/SKILL.md` (or `common/skills/...`).
2. Frontmatter starts on line 1:
   ```yaml
   ---
   name: skill-name            # lowercase, digits, hyphens; equals the folder name; unique across the repo
   description: Use when ...   # starts with "Use", at most 220 chars; the trigger text, match how people phrase tasks
   ---
   ```
3. Body of at most 150 lines: imperative rules, checklists, small tables. No tutorials, no long code dumps.
4. Detail needed only sometimes goes in `references/<topic>.md`, mentioned in SKILL.md as `references/<topic>.md`.
5. Version-sensitive facts need a date and a source (in `stack.json` and, for detail, `references/versions.md`). Mark anything unverified as "verify".

## Quality bar
- Verified against official docs or release notes; cite the source.
- Prefer rules the agent can act on ("do X, never Y") over explanations.
- No secrets, tokens or personal data. No marketing language.
- Do not copy text from other projects without checking their license; link to them instead.
- Do not duplicate another skill: if two stacks need the same rule, put it in `common/` only when it is truly stack-neutral.

## Pull requests
Describe what changed, which sources you checked, and paste the validator output. Small pull requests are reviewed faster.
