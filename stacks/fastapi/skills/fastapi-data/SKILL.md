---
name: fastapi-data
description: Use when adding a database to FastAPI: SQLAlchemy 2 async sessions, models, Alembic migrations, repositories/services, transactions, N+1 avoidance and pagination.
---
# FastAPI data layer (SQLAlchemy 2 async + Alembic)

## Engine and session
```python
engine = create_async_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)

async def get_session() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        yield session
```
- One engine per process (create in lifespan, `await engine.dispose()` on shutdown). One session per request via a `yield` dependency.
- Async drivers: `asyncpg` (Postgres), `aiosqlite` (SQLite), `aiomysql`/`asyncmy` (MySQL). Never mix a sync driver into async code.

## Models (SQLAlchemy 2 typed style)
```python
class Base(DeclarativeBase): ...

class Item(Base):
    __tablename__ = "items"
    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    name: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
```
- Use `select()` + `await session.execute(...)` / `session.scalars(...)`. No legacy `session.query`.
- Async forbids implicit lazy loading: load relations explicitly with `selectinload` / `joinedload` (or `lazy="raise"` to catch mistakes). This is also the N+1 fix.

## Transactions
- Commit in the service/unit-of-work, not in every repository method. Use `async with session.begin():` for atomic blocks.
- Handle `IntegrityError` -> 409; do not catch-all `Exception`.
- Never share a session between concurrent tasks (`asyncio.gather`); open one per task.

## Migrations (Alembic)
- `alembic revision --autogenerate -m "add items"` then **read and edit** the file; autogenerate misses renames, constraints and data moves.
- Use the async template (`alembic init -t async`). Import all models in `env.py`.
- Migrations are forward-only in production; destructive steps need a backup and approval. Run `alembic upgrade head` in the deploy step, not at app start in multi-instance setups.
- Naming convention on `MetaData` so constraints have stable names.

## Pydantic <-> ORM
- `model_config = ConfigDict(from_attributes=True)` on output schemas.
- Do not reuse ORM classes as request bodies. Map explicitly; never accept `id`, `owner_id`, `is_admin` from clients.

## Pagination and queries
- Always cap `limit`; stable `order_by` (include a unique column); keyset pagination for large tables.
- Select only needed columns for lists. Add indexes for filters and foreign keys; verify with `EXPLAIN`.

## Testing
Use a separate test DB (or SQLite for pure-logic tests, the real engine for integration), a transaction-per-test fixture, and `dependency_overrides[get_session]`.
