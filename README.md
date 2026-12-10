# pulsecheck
Uptime & network monitoring service with an AI agent that diagnoses incidents

## Running locally

Requirements: [Docker](https://www.docker.com/products/docker-desktop/)

1. Create your environment file:
   ```bash
   cp .env.example .env
   ```
2. In `.env`, set `POSTGRES_PASSWORD`, and set `JWT_SECRET_KEY` to a random
   key. The API refuses to start if the key is shorter than 32 characters.
   Generate one with:
   ```bash
   openssl rand -hex 32
   ```
3. Start the services (database migrations run automatically):
   ```bash
   docker compose up --build
   ```
4. Open http://127.0.0.1:8000/docs
