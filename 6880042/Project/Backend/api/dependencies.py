
"""Modulbeschreibung

    Dieses Modul stellt gemeinsame
    Abhängigkeiten der API-Endpunkte bereit.

    author: Lilly Dürr
    date: 2026-11-16
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-040 und KI-049.

from fastapi import Depends

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from sqlalchemy.orm import Session

from Backend.config import get_secret_key
from Backend.database import get_db

from Backend.models.user import User
from Backend.models.user_session import UserSession

from Backend.services.user_service import UserService

from Backend.services.exceptions import (
    InvalidTokenError,
    SessionInvalidError
)


bearer_scheme = HTTPBearer(
    auto_error=False
)


def get_user_service(
    db: Session = Depends(get_db)
) -> UserService:
    """Erstellt einen UserService.

    Test:
        - Die Datenbanksitzung wird übergeben.
        - Der geheime JWT-Schlüssel wird übergeben.
    """
    return UserService(
        db,
        get_secret_key()
    )


def get_access_token(
    credentials: HTTPAuthorizationCredentials | None
    = Depends(bearer_scheme)
) -> str:
    """Liest den JWT-Token aus dem Anfrageheader.

    Test:
        - Ein vorhandener Bearer-Token wird
          zurückgegeben.
        - Ein fehlender Token führt zu
          InvalidTokenError.
        - Ein ungültiges Authentifizierungsschema
          wird abgelehnt.
    """
    if (
        credentials is None
        or credentials.scheme.lower() != "bearer"
        or not credentials.credentials
    ):

        raise InvalidTokenError(
            "Eine Anmeldung ist erforderlich."
        )

    return credentials.credentials


def get_current_session(
    access_token: str = Depends(get_access_token),

    service: UserService = Depends(
        get_user_service
    )
) -> UserSession:
    """Ermittelt die aktuell gültige Sitzung.

    Test:
        - Eine gültige Sitzung wird zurückgegeben.
        - Eine abgelaufene Sitzung wird abgelehnt.
        - Eine gelöschte Sitzung wird abgelehnt.
    """
    return service._verify_access_token(
        access_token
    )


def get_current_user(
    session: UserSession = Depends(
        get_current_session
    ),

    service: UserService = Depends(
        get_user_service
    )
) -> User:
    """Ermittelt den aktuell angemeldeten Benutzer.

    Test:
        - Der angemeldete Benutzer wird ermittelt.
        - Ein nicht mehr vorhandener Benutzer
          führt zu SessionInvalidError.
    """
    try:

        return service.get_user(
            session.user_id
        )

    except LookupError:

        raise SessionInvalidError(
            "Der Benutzer ist nicht mehr vorhanden."
        ) from None


# End of module
