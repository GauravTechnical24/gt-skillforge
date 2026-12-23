# AGENTS.md (Django)
Stack: Django 6.1 (6.2 LTS due Apr 2027) · DRF or Django Ninja · PostgreSQL
Commands: `python manage.py check --deploy` · `python manage.py makemigrations --check` · `pytest`
Rules: fat models/services, thin views; `select_related`/`prefetch_related` to avoid N+1; migrations committed and reviewed; `DEBUG=False`, `ALLOWED_HOSTS`, secrets from env in prod; always upgrade to the latest patch release.
Skills to use: django-core, django-api, django-data-perf, django-security-deploy.
