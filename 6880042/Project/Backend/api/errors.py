
"""Modulbeschreibung

    Dieses Modul stellt die zentrale
    Fehlerbehandlung der DividendLife-API bereit.

    author: Lilly Dürr
    date: 2026-11-16
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-047.

import logging

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from starlette.exceptions import (
    HTTPException as StarletteHTTPException
)

from Backend.schemas.errors import (
    ErrorResponse,
    FieldErrorResponse
)

from Backend.services.exceptions import (
    SessionExpiredError,
    SessionInvalidError
)


logger = logging.getLogger(__name__)


ALLOWED_FIELDS = {
    "full_name",
    "birth_date",
    "username",
    "password",
    "password_confirmation",
    "current_password",
    "new_password",
    "stock_id",
    "position_id",
    "quantity",
    "confirmed_price",
    "start_date",
    "end_date",
    "period",
    "expense_id",
    "expense_name",
    "monthly_amount"
}


def resolve_http_error(
    request: Request,
    status_code: int
) -> tuple[str, str]:
    """Ordnet HTTP-Fehlern sichere Fehlercodes zu.

    Test:
        - HTTP 401 beim Login liefert
          INVALID_CREDENTIALS.
        - HTTP 401 bei geschützten Endpunkten
          liefert INVALID_TOKEN.
        - Eine fehlende Aktie liefert
          STOCK_NOT_FOUND.
        - Eine fehlende Kaufposition liefert
          POSITION_NOT_FOUND.
        - Unbekannte Fehler erhalten einen
          allgemeinen Fehlercode.
    """
    path = request.url.path

    if status_code == 400:

        return (
            "INVALID_REQUEST",
            "Die Anfrage enthält ungültige Angaben."
        )

    if status_code == 401:

        if path == "/api/v1/auth/login":

            return (
                "INVALID_CREDENTIALS",
                "Benutzername oder Passwort ist falsch."
            )

        return (
            "INVALID_TOKEN",
            "Die Anmeldung ist ungültig oder abgelaufen."
        )

    if status_code == 403:

        if path in {
            "/api/v1/users/me",
            "/api/v1/users/me/password"
        }:

            return (
                "INVALID_PASSWORD",
                "Das aktuelle Passwort ist falsch."
            )

        return (
            "FORBIDDEN",
            "Der Zugriff ist nicht erlaubt."
        )

    if status_code == 404:

        if path.startswith("/api/v1/stocks/"):

            return (
                "STOCK_NOT_FOUND",
                "Die Aktie wurde nicht gefunden."
            )

        if path.startswith("/api/v1/portfolio/buy/"):

            return (
                "STOCK_NOT_FOUND",
                "Die Aktie wurde nicht gefunden."
            )

        if path.startswith("/api/v1/portfolio/sell/"):

            return (
                "POSITION_NOT_FOUND",
                "Die Kaufposition wurde nicht gefunden."
            )

        if path.startswith("/api/v1/expenses/"):

            return (
                "EXPENSE_NOT_FOUND",
                "Die Ausgabe wurde nicht gefunden."
            )

        return (
            "NOT_FOUND",
            "Die angeforderte Ressource wurde nicht gefunden."
        )

    if status_code == 405:

        return (
            "METHOD_NOT_ALLOWED",
            "Die HTTP-Methode ist nicht erlaubt."
        )

    if status_code == 409:

        if path == "/api/v1/auth/register":

            return (
                "USERNAME_EXISTS",
                "Der Benutzername ist bereits vergeben."
            )

        return (
            "CONFLICT",
            "Die Anfrage steht im Konflikt mit vorhandenen Daten."
        )

    if status_code == 422:

        return (
            "VALIDATION_ERROR",
            "Die Anfrage enthält ungültige Eingaben."
        )

    if status_code == 503:

        if path == "/health":

            return (
                "DATABASE_UNAVAILABLE",
                "Die Datenbank ist nicht erreichbar."
            )

        return (
            "STOCK_DATA_UNAVAILABLE",
            "Aktuelle Kursdaten sind nicht verfügbar."
        )

    if status_code >= 500:

        return (
            "INTERNAL_ERROR",
            "Ein interner Fehler ist aufgetreten."
        )

    return (
        "HTTP_ERROR",
        "Die Anfrage konnte nicht verarbeitet werden."
    )


async def http_exception_handler(
    request: Request,
    exception: StarletteHTTPException
) -> JSONResponse:
    """Erzeugt einheitliche HTTP-Fehlerantworten.

    Test:
        - Der ursprüngliche HTTP-Statuscode
          bleibt erhalten.
        - Authentifizierungsheader bleiben erhalten.
        - Interne Exception-Texte werden
          nicht an den Benutzer übertragen.
    """
    error_code, message = resolve_http_error(
        request,
        exception.status_code
    )

    error = ErrorResponse(
        error_code=error_code,
        message=message
    )

    return JSONResponse(
        status_code=exception.status_code,

        content=error.model_dump(
            mode="json"
        ),

        headers=exception.headers
    )


async def validation_error_handler(
    request: Request,
    exception: RequestValidationError
) -> JSONResponse:
    """Verarbeitet fehlerhafte Eingabedaten.

    Test:
        - Ungültige Aktienanzahlen führen
          zu HTTP 422.
        - Bekannte Eingabefelder werden
          in field_errors angegeben.
        - Unbekannte Feldnamen werden
          durch request ersetzt.
        - Passwörter und ursprüngliche
          Eingabewerte werden nicht ausgegeben.
    """
    field_errors = []

    seen_fields = set()

    for error in exception.errors():

        location = error.get(
            "loc",
            ()
        )

        field = (
            location[-1]
            if location
            else "request"
        )

        if (
            not isinstance(field, str)
            or field not in ALLOWED_FIELDS
        ):

            field = "request"

        if field in seen_fields:

            continue

        seen_fields.add(field)

        field_errors.append(
            FieldErrorResponse(
                field=field,
                message="Die Eingabe ist ungültig."
            )
        )

    response = ErrorResponse(
        error_code="VALIDATION_ERROR",

        message=(
            "Die Anfrage enthält "
            "ungültige Eingaben."
        ),

        field_errors=field_errors
    )

    return JSONResponse(
        status_code=422,

        content=response.model_dump(
            mode="json"
        )
    )


async def internal_error_handler(
    request: Request,
    exception: Exception
) -> JSONResponse:
    """Verarbeitet unerwartete interne Fehler.

    Test:
        - Unerwartete Fehler führen zu HTTP 500.
        - Der Fehlercode lautet INTERNAL_ERROR.
        - Interne Fehlermeldungen werden
          nicht an den Benutzer übertragen.
        - Sensible Eingabedaten werden
          nicht protokolliert.
    """
    logger.error(
        "Interner API-Fehler: %s",
        type(exception).__name__
    )

    error = ErrorResponse(
        error_code="INTERNAL_ERROR",

        message=(
            "Ein interner Fehler ist aufgetreten."
        )
    )

    return JSONResponse(
        status_code=500,

        content=error.model_dump(
            mode="json"
        )
    )



async def session_error_handler(
    request: Request,
    exception: PermissionError
) -> JSONResponse:
    """Verarbeitet fachliche Sitzungsfehler.

    Test:
        - InvalidTokenError führt zu INVALID_TOKEN.
        - SessionExpiredError führt zu SESSION_EXPIRED.
        - SessionInvalidError führt zu SESSION_INVALID.
        - Alle Sitzungsfehler liefern HTTP 401.
        - Der Bearer-Authentifizierungsheader
          wird gesetzt.
    """
    if isinstance(
        exception,
        SessionExpiredError
    ):

        error_code = "SESSION_EXPIRED"

        message = "Die Sitzung ist abgelaufen."

    elif isinstance(
        exception,
        SessionInvalidError
    ):

        error_code = "SESSION_INVALID"

        message = "Die Sitzung ist nicht mehr gültig."

    else:

        error_code = "INVALID_TOKEN"

        message = "Die Anmeldung ist ungültig."

    error = ErrorResponse(
        error_code=error_code,
        message=message
    )

    return JSONResponse(
        status_code=401,

        content=error.model_dump(
            mode="json"
        ),

        headers={
            "WWW-Authenticate": "Bearer"
        }
    )




# End of module
