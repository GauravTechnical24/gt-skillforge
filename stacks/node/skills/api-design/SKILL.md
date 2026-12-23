---
name: api-design
description: Use to design or review REST/JSON APIs: resources, status codes, pagination, errors, idempotency, versioning, auth, OpenAPI, rate limits.
---

# API design

- **Resources:** plural nouns, nested only one level (`/users/{id}/orders`); verbs only for true actions (`POST /orders/{id}/cancel`). Methods: GET safe, PUT/DELETE idempotent, POST creates/acts, PATCH partial update.
- **Status codes:** 200/201 (+`Location`)/204; 400 malformed, 401 unauthenticated, 403 forbidden, 404, 409 conflict, 422 validation, 429 (+`Retry-After`), 5xx server. Never 200 with an error body.
- **Errors:** one shape, e.g. `{ "error": { "code": "VALIDATION_FAILED", "message": "…", "details": [{ "field": "email", "issue": "…" }], "requestId": "…" } }` (or RFC 9457 problem details). Stable machine codes; human messages safe to show.
- **Pagination:** cursor-based for large/changing lists (`?limit=50&cursor=…` → `{ items, nextCursor }`), max limit enforced; offset only for small static sets. Filtering/sorting via allowlisted fields.
- **Idempotency:** `Idempotency-Key` header on payment/order-style POSTs, stored with the result; retries safe.
- **Concurrency:** ETag/`If-Match` or version columns to avoid lost updates.
- **Versioning:** additive changes only within a version; breaking changes → new version (`/v2` or header) with a deprecation window.
- **Formats:** UTC ISO-8601 timestamps, money as integer minor units + currency code, ids as opaque strings, snake_case or camelCase consistently.
- **Contract:** write OpenAPI first or generate it from schemas; contract tests; never change responses silently.
- **Security:** authz on every resource, rate limits per user/IP, request size limits, CORS allowlist, no sensitive data in URLs, audit log for sensitive actions.
