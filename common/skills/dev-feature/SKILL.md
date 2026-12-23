---
name: dev-feature
description: Use to implement a feature or change in any stack: confirm criteria, copy local patterns, plan, build a thin slice, test, report.
---

# Feature workflow

1. **Intake:** objective, acceptance criteria, constraints, contracts that must not change. Propose criteria if missing.
2. **Inspect:** locate the module and one similar feature; copy its pattern. List files likely to change.
3. **Plan** (required if >3 files, a new dependency, schema or API change): files, data flow, state, tests, risks, "not doing". Wait for approval.
4. **Implement** a thin vertical slice: types/contracts → data access → logic → UI/handler → tests. Loading, empty, error and permission-denied states are part of the feature.
5. **Validate** with `dev-test-gate`; review the diff with `dev-review`.
6. **Report:**

```
Done: <one line>
Files: <list>
Criteria: ✔/✘ each
Checks: <commands + results>
Not verified / follow-ups:
```

Rules: smallest diff that satisfies the criteria; no unrelated refactors; no new dependency without a one-line justification (use `dev-adr` if non-trivial); follow the repo's existing patterns over defaults; do not change public contracts silently.
