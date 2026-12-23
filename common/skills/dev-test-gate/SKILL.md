---
name: dev-test-gate
description: Use before saying work is done: run format, lint, typecheck, tests, build narrowest-first and report exactly what ran.
---

# Validation gate

Run narrowest first, widen only if green:

1. Format check → 2. Lint → 3. Typecheck → 4. Unit tests for touched code → 5. Full test suite → 6. Build/compile → 7. Integration/e2e for affected journeys → 8. Manual check of acceptance criteria and error paths.

Find commands in `package.json` scripts, `Makefile`, CI config or AGENTS.md; do not guess.

Test quality: deterministic (no real network, clock, randomness), one behavior per test, assert observable outcomes, cover failure paths. A bug fix needs a regression test. Money, auth, data loss and sync get integration tests.

Rules:
- Never claim success without running it; quote command and result.
- A failure present on the base commit is reported, not hidden.
- Do not edit or delete a test to pass unless the requirement changed (explain).
- Anything you could not run (no device, no secrets, no network) goes under "Not verified".
