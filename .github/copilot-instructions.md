<!-- .github/copilot-instructions.md -->
# Copilot / AI Agent Instructions — module12_is601

This file captures the minimal, actionable knowledge an AI coding agent needs to be productive in this repository.

1. Project overview
- **Framework:** FastAPI app instance in `app/main.py` (lifespan creates DB tables).
- **ORM:** SQLAlchemy models live under `app/models/` (`user.py`, `calculation.py`). `Calculation` uses polymorphic types (`Addition`, `Division`, etc.).
- **Configuration:** Settings via `app/core/config.py` (Pydantic `Settings`). Environment overrides from `.env`.
- **Auth:** JWT and password utilities in `app/auth/` (`jwt.py`, `dependencies.py`). Tokens may optionally be blacklisted via Redis (`app/auth/redis.py`).
- **Database:** Database engine and session provided in `app/database.py`. Tests use `get_engine` / `get_sessionmaker` to build an isolated test engine.

2. Key behaviours & patterns to follow
- DB session lifecycle: functions use `get_db()` as a FastAPI dependency — callers **commit/rollback** explicitly (see `app/main.py` register/login/create endpoints). When creating records, the model factory methods often return an instance but do not commit; commit is done by the caller.
- Token creation: use `app.auth.jwt.create_token(...)` and token types from `app/schemas/token.py`.
- Password hashing/verification: `get_password_hash()` and `verify_password()` live in `app/auth/jwt.py` and are used by `app/models/user.py`.
- Calculation model: use `Calculation.create(type, user_id, inputs)` to construct correct polymorphic instance and then call `get_result()` before persisting.

3. Tests and developer workflows
- Run the full test suite with coverage (configured in `pytest.ini`):
  - `pytest` (the `addopts` in `pytest.ini` already enables coverage reporting)
- Custom pytest flags used by tests in `tests/conftest.py`:
  - `--preserve-db` : retain test database after run
  - `--run-slow` : enable tests marked `slow`
- Tests start a real test server via: `uvicorn app.main:app --host 127.0.0.1 --port <port>` and rely on the `/health` endpoint to confirm readiness (see `tests/conftest.py`). Keep `/health` intact when modifying startup logic.

4. Typical commands (examples)
- Run the API locally (same command used by tests):
  - `uvicorn app.main:app --host 127.0.0.1 --port 8000`
- Run tests with coverage:
  - `pytest`
- Initialize DB (dev script):
  - `python app/database_init.py`

5. Project-specific gotchas and conventions
- `app/core/config.py` exposes `settings` and `get_settings()`; prefer `get_settings()` where cached settings are desired.
- `User.register(...)` and many model `create` methods add objects to the session but do not `commit()` — the HTTP handlers and test fixtures explicitly commit. Avoid double-committing.
- Two different `get_current_user` styles exist: `app/auth/jwt.py` (resolves a `User` from DB) and `app/auth/dependencies.py` (returns a `UserResponse` from token payload without DB lookup). Check which dependency is imported where — `app/main.py` uses `get_current_active_user` from `app.auth.dependencies`.
- Tests construct a test `engine` using `get_engine(database_url=...)` and `get_sessionmaker(engine)` from `app/database.py` — reuse these helpers when writing new tests that need isolated DBs.

6. Files to inspect for context
- Runtime: `app/main.py`
- ORM & models: `app/models/user.py`, `app/models/calculation.py`
- DB helpers: `app/database.py`, `app/database_init.py`
- Auth: `app/auth/jwt.py`, `app/auth/dependencies.py`
- Settings: `app/core/config.py`
- Tests entry & fixtures: `tests/conftest.py`, `tests/unit/`, `tests/integration/`, `tests/e2e/`

7. When asking the maintainer
- Confirm desired default `DATABASE_URL` and whether Redis blacklisting is required for new features.
- If changing startup logic (lifespan in `app/main.py`), confirm how tests should wait for readiness (they expect `/health`).

If anything above is unclear or you want more detail in a specific area (tests, auth, or the calculation polymorphism), tell me which part to expand and I will iterate.
