# Database persistence

The persistence schema is ready for PostgreSQL through SQLAlchemy. The current API keeps JSON storage as a local fallback while Docker/PostgreSQL is unavailable.

Core tables:

- `users`
- `documents`
- `conversations`
- `messages`

Repository classes now isolate database operations from the API. The remaining migration task is switching each endpoint from JSON fallback calls to these repositories once PostgreSQL is running.
