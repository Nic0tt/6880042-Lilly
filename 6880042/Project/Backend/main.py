

"""Modulbeschreibung

    Dieses Modul stellt die zentrale
    FastAPI-Backend-Anwendung bereit.

    author: Lilly Dürr
    date: 2026-11-16
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-038, KI-040, KI-041, KI-043,
# KI-045, KI-046 und KI-047.

from contextlib import asynccontextmanager

from fastapi import (
    FastAPI,
    HTTPException
)

from fastapi.exceptions import RequestValidationError

from starlette.exceptions import (
    HTTPException as StarletteHTTPException
)

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from Backend.config import get_secret_key

from Backend.database import (
    engine,
    init_db,
    SessionLocal
)

from Backend.tasks.scheduler import Scheduler

from Backend.api.auth import router as auth_router
from Backend.api.users import router as users_router
from Backend.api.stocks import router as stocks_router
from Backend.api.portfolio import router as portfolio_router
from Backend.api.dividends import router as dividends_router
from Backend.api.expenses import router as expenses_router
from Backend.api.dashboard import router as dashboard_router

from Backend.api.errors import (
    http_exception_handler,
    validation_error_handler,
    internal_error_handler,
    session_error_handler
)

from Backend.services.exceptions import (
    InvalidTokenError,
    SessionExpiredError,
    SessionInvalidError
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Verwaltet den Lebenszyklus des Backends.

    Test:
        - Beim Start wird der JWT-Schlüssel
          überprüft.
        - Die Datenbank wird initialisiert.
        - Der Scheduler wird gestartet.
        - Beim Beenden wird der Scheduler gestoppt.
        - Datenbankverbindungen werden freigegeben.
    """
    scheduler = None

    try:

        get_secret_key()

        init_db()

        scheduler = Scheduler(
            SessionLocal
        )

        app.state.scheduler = scheduler

        scheduler.start()

        yield

    finally:

        try:

            if scheduler is not None:

                scheduler.stop()

        finally:

            engine.dispose()


app = FastAPI(
    title="DividendLife Backend",

    version="1.0.0",

    lifespan=lifespan
)


# --------------------------------------------------
# API-Router
# --------------------------------------------------

app.include_router(
    auth_router,
    prefix="/api/v1"
)

app.include_router(
    users_router,
    prefix="/api/v1"
)

app.include_router(
    stocks_router,
    prefix="/api/v1"
)

app.include_router(
    portfolio_router,
    prefix="/api/v1"
)

app.include_router(
    dividends_router,
    prefix="/api/v1"
)

app.include_router(
    expenses_router,
    prefix="/api/v1"
)

app.include_router(
    dashboard_router,
    prefix="/api/v1"
)


# --------------------------------------------------
# Zentrale Fehlerbehandlung
# --------------------------------------------------

app.add_exception_handler(
    StarletteHTTPException,
    http_exception_handler
)

app.add_exception_handler(
    RequestValidationError,
    validation_error_handler
)

app.add_exception_handler(
    Exception,
    internal_error_handler
)


# --------------------------------------------------
# System-Endpunkte
# --------------------------------------------------

@app.get("/")
def root() -> dict:
    """Liefert grundlegende Anwendungsinformationen.

    Test:
        - Der Endpunkt liefert HTTP 200.
        - Der Anwendungsname lautet DividendLife.
        - Der Status lautet running.
    """
    return {
        "application": "DividendLife",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
def health_check() -> dict:
    """Überprüft die Datenbankverbindung.

    Test:
        - Eine erreichbare Datenbank führt
          zu HTTP 200.
        - Eine nicht erreichbare Datenbank
          führt zu HTTP 503.
        - Interne Datenbankfehler werden
          nicht an den Benutzer übertragen.
    """
    try:

        with engine.connect() as connection:

            connection.execute(
                text("SELECT 1")
            )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=503,
            detail="Die Datenbank ist nicht erreichbar."
        ) from None

    return {
        "status": "healthy",
        "database": "connected"
    }


# --------------------------------------------------
# Fachliche Sitzungsfehler
# --------------------------------------------------

app.add_exception_handler(
    InvalidTokenError,
    session_error_handler
)

app.add_exception_handler(
    SessionExpiredError,
    session_error_handler
)

app.add_exception_handler(
    SessionInvalidError,
    session_error_handler
)




# End of module
