
"""Modulbeschreibung

    Dieses Modul stellt die API-Endpunkte für
    Registrierung, Anmeldung und Abmeldung bereit.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-040.

from datetime import timezone

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response
)

from sqlalchemy.exc import IntegrityError

from Backend.api.dependencies import (
    get_user_service,
    get_access_token
)

from Backend.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    TokenResponse
)

from Backend.services.user_service import UserService
from Backend.services.exceptions import UsernameExistsError

router = APIRouter(
    prefix="/auth",
    tags=["Authentifizierung"]
)


def _build_token_response(
    service: UserService,
    access_token: str
) -> TokenResponse:
    """Erstellt die Antwort mit Token und Ablaufzeit.

    Test:
        - Der übergebene Token wird zurückgegeben.
        - Die Ablaufzeit entspricht der gespeicherten
          Benutzersitzung.
        - Die Ablaufzeit enthält die UTC-Zeitzone.
    """
    session = service._verify_access_token(
        access_token
    )

    expires_at = session.expires_at

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(
            tzinfo=timezone.utc
        )

    return TokenResponse(
        access_token=access_token,
        expires_at=expires_at
    )


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=201
)
def register(
    request: RegisterRequest,
    service: UserService = Depends(get_user_service)
) -> TokenResponse:
    """Registriert einen neuen Benutzer.

    Test:
        - Gültige Daten führen zu HTTP 201
          und einem JWT-Token.
        - Ungültige Registrierungsdaten führen
          zu HTTP 400.
        - Ein Datenbankkonflikt führt zu HTTP 409.
        - Bei einem Fehler erfolgt ein Rollback.
    """
    try:
        access_token = service.register_user(
            request.full_name,
            request.birth_date,
            request.username,
            request.password,
            request.password_confirmation
        )

        response = _build_token_response(
            service,
            access_token
        )

        service.db.commit()

        return response

    except IntegrityError:

        service.db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Die Registrierung verursacht einen Datenkonflikt."
        ) from None

    except UsernameExistsError:

        service.db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Der Benutzername ist bereits vergeben."
        ) from None

    except ValueError as error:

        service.db.rollback()

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from None

    except Exception:

        service.db.rollback()

        raise


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    request: LoginRequest,
    service: UserService = Depends(get_user_service)
) -> TokenResponse:
    """Meldet einen vorhandenen Benutzer an.

    Test:
        - Gültige Zugangsdaten führen zu HTTP 200.
        - Ein falsches Passwort führt zu HTTP 401.
        - Ein unbekannter Benutzer führt zu HTTP 401.
        - Eine erfolgreiche Anmeldung wird gespeichert.
    """
    try:
        access_token = service.login_user(
            request.username,
            request.password
        )

        response = _build_token_response(
            service,
            access_token
        )

        service.db.commit()

        return response

    except PermissionError:

        service.db.rollback()

        raise HTTPException(
            status_code=401,
            detail="Benutzername oder Passwort ist falsch.",
            headers={"WWW-Authenticate": "Bearer"}
        ) from None

    except Exception:

        service.db.rollback()

        raise


@router.post(
    "/logout",
    status_code=204
)
def logout(
    access_token: str = Depends(get_access_token),
    service: UserService = Depends(get_user_service)
) -> Response:
    """Beendet die aktuelle Benutzersitzung.

    Test:
        - Eine gültige Sitzung wird gelöscht.
        - Die Antwort enthält HTTP 204 ohne Inhalt.
        - Ein ungültiger Token führt zu HTTP 401.
    """
    try:
        service.logout_user(
            access_token
        )

        service.db.commit()

        return Response(
            status_code=204
        )

    except PermissionError:

        service.db.rollback()

        raise

    except Exception:

        service.db.rollback()

        raise


# End of module
