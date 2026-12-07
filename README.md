# LEP Multi-Country Platform

Django assessment project for country-scoped operations across Westeros, Essos, and Ulthos, with central LEP reporting.

## Stack and features

- Django 5.2, Django REST Framework, and PostgreSQL.
- Docker Compose development environment for WSL/Linux.
- Country, membership/role, country configuration, and beneficiary record models.
- Token-authenticated API with country scoping, dashboards, filters, pagination, and throttling.
- Django session login and admin.
- Automated API and health endpoint tests.

The browser dashboard still shows the starter's illustrative counts. Persisted statistics are available from the dashboard API.

## Run locally with Docker

Requirements: WSL/Linux, Docker Engine, and Docker Compose.

```bash
git clone git@github.com:tluoy/lep_multi-Country_platform.git
cd lep_multi-Country_platform
docker compose up --build -d
docker compose ps
docker compose logs --tail=40 web
```

Compose applies migrations when the web service starts. Create an admin account:

```bash
docker compose exec web python manage.py createsuperuser
```

Open:

- App: http://localhost:8000/
- Admin: http://localhost:8000/admin/
- Health: http://localhost:8000/health/

The project directory is bind-mounted into the web container so source edits and generated migration files remain in Git. PostgreSQL data persists in the `postgres_data` volume. `docker compose down -v` deletes that database volume.

## Environment variables

The Compose web service receives these variables from `compose.yaml`. The current values are for local development only.

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Django signing key. Replace the development value before any shared deployment. |
| `DJANGO_DEBUG` | Django debug mode; true by default for local work. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated allowed host names. |
| `DB_ENGINE` | Selects PostgreSQL when set to `postgres`; otherwise settings fall back to SQLite. |
| `POSTGRES_DB` | PostgreSQL database name. |
| `POSTGRES_USER` | PostgreSQL user. |
| `POSTGRES_PASSWORD` | Local PostgreSQL password. |
| `POSTGRES_HOST` | Database host; Compose uses its `db` service. |
| `POSTGRES_PORT` | PostgreSQL port. |

Never commit real secrets.

## API authentication and use

Create a token for a Django user:

```bash
docker compose exec web python manage.py drf_create_token YOUR_USERNAME
```

Send it as `Authorization: Token YOUR_TOKEN`. Country membership determines API visibility and write permissions. See [API.md](API.md) for routes and examples.

## Tests and coverage

The development image includes Coverage.py:

```bash
docker compose exec web coverage run --source=core manage.py test
docker compose exec web coverage report --fail-under=30P
```

## Git workflow

Work on a `feature/*` branch, push it, and open a pull request into `dev`. After review and checks, open a pull request from `dev` into protected `main`. Keep commits focused and descriptive.

## Deployment notes

The included Compose file and Dockerfile run Django's development server with assessment-only credentials. They are not production deployment settings. A real deployment should use a production WSGI/ASGI server, managed PostgreSQL, HTTPS, a strong secret supplied by a secret manager, `DEBUG=False`, explicit allowed hosts, static asset serving, database backups, and a shared cache for throttling. Token expiry/rotation and operational monitoring also need a deployment policy.