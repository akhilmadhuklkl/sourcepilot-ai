# Database persistence

The persistence schema is ready for PostgreSQL through SQLAlchemy. The current API keeps JSON storage as a local fallback while Docker/PostgreSQL is unavailable.

Core tables:

- `users`
- `documents`
- `conversations`
- `messages`

Repository classes now isolate database operations from the API. Set `PERSISTENCE_MODE=sqlalchemy` to use database-backed documents, authentication, and conversations; JSON remains the default fallback for local development.
