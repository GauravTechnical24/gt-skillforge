---
name: dev-discover
description: Use first in an unfamiliar or existing repo: map stack, versions, commands, architecture and risks without editing code.
---

# Discover (read-only)

1. `git status` first; never disturb uncommitted work.
2. Read README, AGENTS.md, package/build manifest, lockfile, lint/format config, CI config.
3. Record runtime and tool versions (`node -v`, `npm ls --depth=0`, `flutter --version`, etc.). Compare with the matching stack skill's version notes (its `references/` folder), if any.
4. Outline folders two levels deep; find entry points, routing, data layer, auth, config, tests.
5. Run the cheapest checks (lint, typecheck, unit tests, build) and note failures; do not fix yet.
6. Risk scan: secrets, outdated or abandoned dependencies, unsafe defaults, missing tests, files over ~500 lines, platform deadlines.

Rules: no edits; do not ask what the files already answer; verify version-sensitive claims against official docs.

Output (under ~60 lines):

```
Stack & versions:
Structure (path → role):
Run / test / build commands:
Findings (ranked, path:line):
Suggested next steps:
Open questions:
```
