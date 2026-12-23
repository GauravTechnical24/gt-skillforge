---
name: fastapi-core
description: Use when building FastAPI endpoints: routers, Pydantic v2 models, dependency injection, lifespan, validation, errors, background work, OpenAPI and project layout.
---
# FastAPI core

FastAPI is pre-1.0: pin the version and read the release notes on upgrade. The FastAPI team also ships an official version-aware agent skill (`uvx library-skills` in the project); prefer it for version-specific features and use this skill for the conventions below.

## Layout
```
app/
  main.py            # app = FastAPI(lifespan=lifespan); include_router(...)
  core/config.py     # pydantic-settings Settings (env), get_settings()
  api/v1/<feature>.py  # APIRouter per feature
  schemas/           # Pydantic models (request/response)
  models/            # ORM models
  services/          # business logic (no FastAPI imports)
  deps.py            # shared dependencies
tests/
```

## Endpoints
```python
router = APIRouter(prefix="/items", tags=["items"])

@router.get("/{item_id}", response_model=ItemOut)
async def read_item(item_id: int, svc: Annotated[ItemService, Depends(get_service)]) -> ItemOut:
    item = await svc.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item
```
- Separate input and output models (`ItemCreate`, `ItemOut`); never return ORM objects or secrets (password hashes) directly. Use `response_model` or a return annotation.
- Use `Annotated[...]` for `Depends`, `Query`, `Path`, `Body`. Constrain inputs (`Field(ge=1, max_length=100)`, `Literal`/enums).
- Correct status codes: 201 create, 204 no content, 404, 409 conflict, 422 validation (automatic).
- `async def` only when the body awaits async I/O. Plain `def` endpoints run in a thread pool; blocking calls inside `async def` stall the whole loop.

## Dependencies
- Dependencies for auth, DB session, pagination, settings. Use `yield` dependencies for resources (session) so cleanup always runs.
- Override in tests with `app.dependency_overrides[...]`.
- Auth: verify tokens in a dependency; authorize per resource (owner/role check), not just "is logged in".

## Lifespan and config
- Create/close shared clients (DB engine, HTTP client) in a `lifespan` context manager on `app.state`; do not use deprecated `on_event`.
- Settings via `pydantic-settings`; no secrets in code; fail fast on missing config.

## Errors and responses
- Domain exceptions in services; map them with `@app.exception_handler` to a consistent JSON error shape. Do not leak stack traces or SQL errors.
- Pagination: `limit` (capped) + `offset`/cursor; return total only if cheap.
- Long work: `BackgroundTasks` for small fire-and-forget; a real queue (Celery, ARQ, Dramatiq) for anything that must survive a restart.
- Middleware: CORS with explicit origins (not `*` with credentials), request-id, timing.

## Checklist
Typed models both ways · authz tested · no blocking in async · `response_model` set · OpenAPI examples sensible · lint, type check, tests pass.
