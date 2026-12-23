---
name: dev-adr
description: Use when adding a dependency, changing architecture, schema or API contracts: record the decision as a short ADR in docs/adr.
---

# Architecture Decision Record

Write an ADR when: adding a non-trivial dependency, picking a framework/database/auth provider, changing data model or public API, or deviating from the project's norms.

File: `docs/adr/NNNN-kebab-title.md` (next number; never renumber).

```
# ADR NNNN: <decision>
Status: Proposed | Accepted | Superseded by NNNN
Date: YYYY-MM-DD
## Context      problem, constraints, why built-ins/existing code are not enough
## Decision     choice, exact version, scope of use, out of scope
## Alternatives each with the reason rejected
## Consequences maintenance status, license, platforms, security/privacy, size, how to replace
```

Dependency checklist: maintained (release in last 12 months), license compatible, supports the current runtime, size acceptable, security history, replacement path. Keep each ADR under one page. Link the ADR from the PR.
