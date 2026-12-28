from fastapi import FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.db import engine
from app.routers import monitors, users

app = FastAPI(title="PulseCheck")
app.include_router(users.router)
app.include_router(monitors.router)


@app.get("/health")
def health():
    """Report whether the API can reach its database."""
    try:
        with engine.connect() as connection:
            # The simplest query that proves the database answers.
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        return JSONResponse(
            status_code=503,
            content={"status": "error", "database": "unavailable"},
        )
    return {"status": "ok", "database": "ok"}
