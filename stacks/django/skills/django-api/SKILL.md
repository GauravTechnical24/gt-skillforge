---
name: django-api
description: Use when building APIs in Django with Django REST Framework or Django Ninja: serializers, viewsets, permissions, auth, pagination, filtering, versioning and API tests.
---
# Django APIs (DRF or Ninja)

Check which the project uses (`rest_framework` or `ninja` in dependencies) and follow it. Do not add both.

## DRF
- `ModelSerializer` with an explicit `fields` list (never `__all__` on models with sensitive fields). Separate serializers for read and write when shapes differ.
- Use `ViewSet` + `Router` for CRUD; `APIView`/`@api_view` for custom actions. Put logic in services; `perform_create` only wires owner/request data.
- Defaults in settings:
```python
REST_FRAMEWORK = {
  "DEFAULT_AUTHENTICATION_CLASSES": [...],
  "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
  "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.CursorPagination",
  "PAGE_SIZE": 50,
  "DEFAULT_THROTTLE_RATES": {"anon": "60/min", "user": "600/min"},
}
```
  Secure by default (`IsAuthenticated`), opt out per view.
- Object-level authorization: override `get_queryset()` to filter by the requesting user, plus a custom `BasePermission.has_object_permission`. Test that user A gets 404/403 for user B's object.
- Filtering: `django-filter` with an explicit `filterset_fields`/`FilterSet`; ordering fields whitelisted.
- Performance: `queryset.select_related/prefetch_related` in the viewset; avoid per-row serializer queries (`SerializerMethodField` hitting the DB).
- Errors: raise `ValidationError`, `NotFound`, `PermissionDenied`; customise `EXCEPTION_HANDLER` for a uniform error shape.
- Versioning: URL prefix (`/api/v1/`) or a header; do not break v1 fields.
- Docs: `drf-spectacular` for OpenAPI.

## Ninja (FastAPI-style on Django)
- `Schema` (Pydantic) for input/output, `Router` per app, `auth=` on the router, `Depends`-like params. Same ORM/authorization rules apply; return schemas, not model instances with sensitive fields.

## Auth
Session auth for same-site browser apps (with CSRF); token/JWT (`djangorestframework-simplejwt`) or OAuth2 for mobile/third parties. Short-lived access tokens, refresh rotation, revoke on password change.

## Tests
`APIClient` / `pytest-django` with factories (`factory_boy`/`model_bakery`). Assert status, body, DB side effects, permission denials, pagination bounds, and query counts with `assertNumQueries` on list endpoints.
