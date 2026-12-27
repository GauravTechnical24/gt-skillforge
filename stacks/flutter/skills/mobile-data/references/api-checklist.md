# API integration checklist

Read when: wiring a new endpoint.

Before wiring a new endpoint:
- [ ] Real contract read (OpenAPI/schema/backend code); required vs optional fields, enums, nullability, date and money formats noted.
- [ ] Auth: which token, scopes, refresh behavior; what a 401 vs 403 means here.
- [ ] DTO + mapper written; unknown enum values map to `unknown`; missing optional fields default safely.
- [ ] Timeouts (connect 10-15 s, receive 30 s), cancellation on screen exit, redacted logging.
- [ ] Error mapping to the typed failure set (network, timeout, unauthorized, forbidden, notFound, validation, server, unknown) in the repository.
- [ ] Retry only idempotent calls (backoff + jitter, max 3, honor Retry-After); POSTs that must retry carry an idempotency key.
- [ ] Pagination: cursor/limit handled, end-of-list state, duplicate and reorder safe.
- [ ] Caching/offline: what is stored, TTL, invalidation after mutation, stale indicator in UI.
- [ ] Tests: success, malformed payload, timeout, 401→refresh→retry, 5xx, empty list, duplicate submit.
- [ ] Observability: request id logged, no tokens/PII in logs.
