---
name: dev-review
description: Use to review a diff, PR or plan: scope, correctness, security, performance, tests, with severity-ranked findings. Run on your own diff before reporting.
---

# Review

Order: scope → correctness → security/privacy → data integrity → performance → error/empty/loading states → tests → readability.

Severity: **blocker** (bug, data loss, security, broken contract) · **major** (likely bug, missing state/test) · **minor** · **nit** (never blocks).

Checks:
- Diff matches the request; unrelated changes flagged.
- Inputs validated at the boundary; outputs encoded; authz on the server, not the client.
- Async: races, cancellation, duplicate submits, cleanup of listeners/timers/subscriptions.
- New dependency justified, maintained, licensed, pinned via lockfile.
- Tests cover success and failure paths and are deterministic.
- Secrets, tokens, PII absent from code and logs.

Rules: separate definite bugs from preferences; propose the minimal fix; never report an unrun check as passing.

Output:

```
Verdict: <one sentence>
Blockers: [path:line] issue → fix
Majors / Minors:
Verified: commands run and results
```
