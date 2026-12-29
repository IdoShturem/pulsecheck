# PulseCheck roadmap

## The product

PulseCheck is an uptime and network monitoring service with an AI agent that investigates incidents.

1. A user registers and adds **monitors** (URLs / APIs / servers to watch).
2. **Workers** check each monitor every few seconds, from **two cloud regions**.
3. Each check measures separately: DNS resolution, TCP connect, TLS handshake
   (+ certificate expiry), HTTP status, TTFB / latency. Results are stored in Postgres.
4. When a monitor's state changes (up → down), an **alert** is sent (webhook or email),
   with flapping handled.
5. When an incident opens, an **AI diagnostic agent** (LLM with tool calling) runs the
   project's own check functions and history queries, and writes a report, e.g.
   *"DNS is fine, TCP handshake passes, the TLS certificate expired two hours ago."*
6. A simple dashboard shows uptime %, p95 latency and incidents.

Multi-region exists to tell "the site is down" apart from "there's a network problem on our side".

## Tech stack

- Python 3.13 + FastAPI, served by uvicorn
- PostgreSQL 17 (SQLAlchemy + Alembic for migrations)
- Redis + arq for the task queue, workers and scheduling
- Docker + docker-compose for local development
- Later: AWS (ECS Fargate or EC2, RDS, Lambda for a second-region probe), Terraform,
  GitHub Actions (pytest + deploy), Nginx with HTTPS, an LLM API with tool calling

## Phases

### Phase 1: Local core (done)

| Branch | Content | Status |
|---|---|---|
| `feature/project-setup` | FastAPI app, `GET /health` | ✅ [#1](https://github.com/IdoShturem/pulsecheck/pull/1) |
| `feature/docker` | Dockerfile, docker-compose with Postgres | ✅ [#2](https://github.com/IdoShturem/pulsecheck/pull/2) |
| `chore/cleanup` | Trailing newlines, `&amp;` in README | ✅ [#3](https://github.com/IdoShturem/pulsecheck/pull/3) |
| `feature/database` | SQLAlchemy + Alembic, DB connection from the API | ✅ [#4](https://github.com/IdoShturem/pulsecheck/pull/4) |
| `feature/users` | `User` model, first migration, password hashing, `POST /users` | ✅ [#5](https://github.com/IdoShturem/pulsecheck/pull/5) |
| `chore/auto-migrations` | One-off `migrate` service in compose | ✅ [#6](https://github.com/IdoShturem/pulsecheck/pull/6) |
| `docs/planning` | This roadmap and the first decision record | ✅ [#7](https://github.com/IdoShturem/pulsecheck/pull/7) |
| `feature/auth` | Login, JWT, an endpoint that requires a logged-in user | ✅ [#8](https://github.com/IdoShturem/pulsecheck/pull/8) |
| `feature/monitors-crud` | `monitors` table + CRUD; a user only sees their own monitors | ✅ [#9](https://github.com/IdoShturem/pulsecheck/pull/9) |
| `refactor` | Per-domain modules, pytest for the endpoints | ✅ [#10](https://github.com/IdoShturem/pulsecheck/pull/10) |
| `chore/missing-tests` | Tests for tokens, monitor updates, input limits and `/health` failures | ✅ [#11](https://github.com/IdoShturem/pulsecheck/pull/11) |
| `fix/input-limits` | Reject ids, names and URLs that exceed database limits | ✅ [#12](https://github.com/IdoShturem/pulsecheck/pull/12) |
| `docs/comments-and-readme` | Docstrings and comments in `app/` | ✅ [#13](https://github.com/IdoShturem/pulsecheck/pull/13) |

### Before Phase 2: Maintenance

| Branch | Content | Status |
|---|---|---|
| `chore/opentelemetry-warning` | FastAPI upgrade that removes a deprecation warning | ✅ [#14](https://github.com/IdoShturem/pulsecheck/pull/14) |
| `chore/ci` | GitHub Actions runs the tests on every PR | |

### Phase 2: Check engine
- arq workers + scheduling.
- DNS / TCP / TLS / HTTP checks done step by step (`socket.getaddrinfo` →
  `socket.create_connection` → `ssl` wrap → HTTP request), to time each stage.
- `check_results` table with an index on `(monitor_id, checked_at)`.
- Uptime % and p95 latency endpoints.
- At the end of the phase: run the containers as a non-root user.
- At the end of the phase: a full README (what the project does, how to run it
  and its tests).

### Phase 3: Alerts
State-change detection, webhook / email, flapping.

- Rate limiting on login and sign-up (needs Redis from Phase 2).
- Email verification on sign-up; it would also stop sign-up from revealing
  which emails are registered.

### Before Phase 4: Reproducible builds
A dependency lock file (e.g. `pip-tools` or `uv`).
`requirements.txt` pins only direct dependencies; transitive ones float, so builds
on different machines or dates can differ.

### Phase 4: Cloud
Terraform, AWS deploy, HTTPS, automatic deployment (CD).

### Phase 5: Multi-region
A probe in a second region reporting to the central API.

### Phase 6: AI diagnostic agent
Tools: DNS lookup, TLS check, cross-region comparison, history query.
Bounded: allowed tools only, a loop limit, cost awareness.

### Phase 7: Polish
README with an architecture diagram, a simple dashboard, logs and metrics.

---

Design decisions are recorded in [`decisions/`](decisions/).
