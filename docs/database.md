# Database persistence

The persistence schema is ready for PostgreSQL through SQLAlchemy. The current API keeps JSON storage as a local fallback while Docker/PostgreSQL is unavailable.

Core tables:

- `users`
- `documents`
- `conversations`
- `messages`

The next persistence step is replacing the JSON repository calls in the API with SQLAlchemy repositories and Alembic migrations.
