# 0001: Run database migrations as a separate step before the API starts

- Status: Accepted
- Date: 2026-12-07
- Implemented in: [#6](https://github.com/IdoShturem/pulsecheck/pull/6)

## Context

The database schema must match the code that runs against it. Schema changes are
Alembic migrations, applied with `alembic upgrade head`.

Until now this was a manual step in the README. Forgetting it left the API running
against a database without its tables, so requests failed at runtime
(for example, `relation "users" does not exist`).

Options considered:

1. **Keep the manual step.** Simple, but easy to forget, and it does not fit an
   automated deploy.
2. **Run migrations in the API's own start command**
   (`alembic upgrade head && uvicorn ...`). Simple, but every API container would
   migrate on start. With several replicas, they would run the same migration at the
   same time and race on the same tables.
3. **A separate one-off step that runs before the API starts.**

## Decision

Option 3. `docker-compose.yml` has a `migrate` service that runs
`alembic upgrade head` once the database is healthy, then exits. The `api` service
starts only after `migrate` exits successfully
(`condition: service_completed_successfully`).

## Consequences

- Local setup is two commands: `cp .env.example .env` and `docker compose up --build`.
- If a migration fails, the API does not start. The failure is visible right away,
  instead of an API that runs against the wrong schema.
- Running `migrate` on every start is safe: Alembic records the applied version in
  the `alembic_version` table and applies only missing migrations.
- One more service to maintain, built from the same image as the API.
- In the cloud (Phase 4) the same idea applies: a one-off migration task before the
  new API version rolls out. During a rollout the old version may still run against
  the new schema, so migrations should stay backward compatible (add a column before
  the code uses it; remove it only after the code stops using it).
