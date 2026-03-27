# Pawsettle Backend

This package contains the Django backend for Pawsettle.

- Canonical test interface: `python manage.py test -v 1`
- Canonical runtime database: PostgreSQL via `DATABASE_URL`
- SQLite is an explicit fallback for tests or local convenience via `ALLOW_SQLITE_FALLBACK=1`
