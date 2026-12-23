---
name: dev-debug
description: Use to diagnose a bug, crash, failing test or build error: reproduce, isolate, fix the root cause, add a regression test.
---

# Debugging

Evidence before edits.

1. **Reproduce** with exact steps, environment, versions, build mode. If not reproducible, state what was tried.
2. **Read the first error**, not the last. Filter noisy output (`| head -n 60`, `| grep -iE "error|fail"`).
3. **Isolate** by layer (UI, state, logic, data, network, config, environment). Use `git bisect` for regressions.
4. **Hypothesize one cause**, test it (log, breakpoint, minimal test). Change one thing at a time.
5. **Fix the root cause** minimally. No drive-by cleanup.
6. **Regression test** that fails before the fix and passes after.
7. **Report:** cause (path:line), evidence, fix, test, checks run, residual risk.

Common traps: stale caches or lockfiles (`rm -rf node_modules .next dist` only after confirming), wrong runtime version, env vars missing in the deploy target, async race, timezone/locale, off-by-one pagination, N+1 queries, swallowed errors.

Never disable a test, lint rule or type check to make the symptom disappear.
