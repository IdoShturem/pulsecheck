# 0002: Authenticate API requests with short-lived JWTs

- Status: Accepted
- Date: 2026-12-08
- Implemented in: [#8](https://github.com/IdoShturem/pulsecheck/pull/8)

## Context

Users register with `POST /users`. Next, endpoints such as the monitors CRUD must
know which user sends each request, so that a user sees and changes only their own
data.

HTTP is stateless, so every request must carry proof of who sent it. Sending the
email and password on every request is a poor fit: the password crosses the network
on every call, and argon2 verification is slow by design. Instead, the user logs in
once with email and password and gets a token, which later requests send instead.

Options considered:

1. **Server-side sessions.** The token is a random ID. The server stores
   `ID → user` (in Postgres, or in Redis from Phase 2) and looks it up on every
   request. Logging out or revoking a stolen token takes effect at once. Needs a
   store that every API replica can reach.
2. **JWT.** The token carries the user ID and an expiry time, signed with a secret
   key that only the server holds. Any API replica can verify it with the key alone.
   A token cannot be revoked before it expires.

At PulseCheck's scale both options work. The lookup that JWT saves is small, since
most requests query the database anyway, and Redis arrives in Phase 2.

## Decision

Option 2, kept simple:

- Login with email and password returns one access token: a JWT signed with
  `HS256`, with the claims `sub` (the user ID) and `exp` (the expiry time).
- The token is short-lived (about an hour). When it expires, the user logs in
  again. No refresh tokens for now.
- Clients send it in the `Authorization: Bearer <token>` header.
- The signing key comes from `.env` and is never committed.
- Built on FastAPI's security tools (`OAuth2PasswordBearer` and dependencies),
  following the approach in FastAPI's documentation.

Why: PulseCheck is API-first, and a bearer token in a header works the same from a
dashboard, a script or `curl`. Following FastAPI's documented approach means less
custom security code. JWT is also widely used and worth understanding first-hand.

`HS256` rather than a key pair such as `RS256`: with `HS256` one secret key both
signs and verifies tokens. The same API issues and verifies them, so the key never
needs to leave it, and one random string is simpler to manage than a key pair. If
another service ever needs to verify tokens without being able to issue them,
switch to a key pair; that change would get a new record.

## Consequences

- A stolen token works until it expires. The short lifetime limits that window.
  Logging out only means the client drops its token.
- A JWT is signed, not encrypted: anyone who holds it can read its claims. It
  carries only the user ID and the expiry time, and it must travel over HTTPS
  (Phase 4).
- Anyone with the signing key can create a token for any user. If the key leaks,
  rotate it; every token issued with the old key stops working.
- Users log in again about once an hour. Refresh tokens can be added later if this
  becomes a problem.
- If revoking a token at once becomes a requirement, server-side sessions
  (option 1) remain the alternative. That change would get a new record.
