---
name: django-core
description: Use when building Django 6.x apps: project layout, models, views, forms, URLs, templates, settings, services, admin and upgrade planning (6.1, 6.2 LTS).
---
# Django core

## Versions
Django 6.1 is current (2026-08-05); 6.2 LTS is due April 2027; 5.2 LTS runs to April 2028. Django 6.x supports Python 3.12-3.14. From 2028 Django moves to one release a year (Django 2028, 2029...). Always upgrade to the latest patch of your series: security releases are frequent. Run `python -Wd manage.py test` to see deprecation warnings before upgrading.

## Layout
```
config/            # settings (base/dev/prod), urls.py, asgi.py, wsgi.py
apps/<app>/        # models.py, services.py, selectors.py, views.py, urls.py, forms.py, admin.py, tests/
templates/  static/
```
One app per bounded context. Use a **custom user model from day one** (`AUTH_USER_MODEL`).

## Rules
- Thin views, rich models/services. Business logic in `services.py` (writes) and `selectors.py` (reads), not in views, forms or signals.
- Models: `__str__`, `Meta.ordering` only when needed, explicit `related_name`, `db_index`/constraints (`CheckConstraint`, `UniqueConstraint`) for invariants, `on_delete` chosen deliberately.
- URLs: `path()` with converters, namespaced with `app_name`; reverse with `reverse()`/`{% url %}` never hard-coded.
- Forms/serializers validate all input; use `ModelForm` for HTML forms; CSRF on for session-auth views.
- Templates: auto-escape stays on; use `|safe` only on trusted, sanitized content.
- Settings: split base/dev/prod, read secrets from the environment (`django-environ` or `os.environ`), never commit `SECRET_KEY`.
- Use the ORM and `transaction.atomic`; use `F()`/`Q()` and `update_fields` instead of read-modify-write races.
- Signals only for decoupled side effects; prefer explicit calls. Never put essential logic in `save()` overrides that bulk operations bypass.

## Migrations
- `makemigrations`, then read the generated file. Commit it. Squash old ones occasionally.
- Data migrations: `RunPython` with reverse function; do not import live models, use `apps.get_model`.
- Zero-downtime pattern: add nullable column -> backfill -> add constraint -> remove old code -> drop.
- CI: `python manage.py makemigrations --check --dry-run`.

## Commands
`manage.py check --deploy`, `test`/`pytest-django`, `shell_plus` (extensions), `showmigrations`, `sqlmigrate app 0003` (inspect SQL before running on prod).

## Admin
Register models with `list_display`, `search_fields`, `list_select_related`; restrict permissions; the admin is for staff, not end users.

## Done
Checks pass (`check --deploy` in prod settings) · migrations committed and reviewed · tests cover views, services and permissions · no N+1 on list pages.
