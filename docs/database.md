# Database persistence

The persistence schema is ready for PostgreSQL through SQLAlchemy. The current API keeps JSON storage as a local fallback while Docker/PostgreSQL is unavailable.

Core tables:

- `users`
- `documents`
- `conversations`
- `messages`

Repository classes now isolate database operations from the API. Set `PERSISTENCE_MODE=sqlalchemy` to use database-backed documents, authentication, and conversations; JSON remains the default fallback for local development.

## Local PostgreSQL workflow

Start PostgreSQL with Docker Compose, set the SQLAlchemy connection string in `services/api/.env`, and apply migrations from `services/api`:

```powershell
docker compose up -d postgres
uv run alembic upgrade head
```

The API creates/uses the same tables through the repository layer. For a lightweight demo, keep `PERSISTENCE_MODE=json`; for production-like local testing, use `PERSISTENCE_MODE=sqlalchemy` and verify migrations against a clean database.
