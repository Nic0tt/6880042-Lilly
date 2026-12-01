
"""Modulbeschreibung

    Dieses Modul stellt die API-Endpunkte für
    die Verwaltung persönlicher Benutzerdaten
    und Benutzerkonten bereit.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-040.

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response
)

from Backend.api.dependencies import (
    get_user_service,
    get_current_user,
    get_current_session
)

from Backend.models.user import User
from Backend.models.user_session import UserSession

from Backend.schemas.users import (
    UpdateNameRequest,
    ChangePasswordRequest,
    DeleteUserRequest,
    UserResponse
)

from Backend.services.user_service import UserService


router = APIRouter(
    prefix="/users",
    tags=["Benutzerverwaltung"]
)


@router.get(
    "/me",
    response_model=UserResponse
)
def get_me(
    user: User = Depends(get_current_user)
) -> UserResponse:
    """Liefert die persönlichen Benutzerdaten.

    Test:
        - Ein angemeldeter Benutzer erhält seine Daten.
        - Eine Anfrage ohne Token führt zu HTTP 401.
        - Der Passwort-Hash wird nicht zurückgegeben.
    """
    return UserResponse.model_validate(
        user
    )


@router.put(
    "/me/name",
    response_model=UserResponse
)
def update_name(
    request: UpdateNameRequest,
    user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service)
) -> UserResponse:
    """Ändert den vollständigen Namen des Benutzers.

    Test:
        - Ein gültiger Name wird gespeichert.
        - Ein ungültiger Name führt zu HTTP 400.
        - Andere Benutzerattribute bleiben unverändert.
    """
    try:
        updated_user = service.update_full_name(
            user.user_id,
            request.full_name
        )

        response = UserResponse.model_validate(
            updated_user
        )

        service.db.commit()

        return response

    except ValueError as error:

        service.db.rollback()

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from None

    except Exception:

        service.db.rollback()

        raise


@router.put(
    "/me/password",
    status_code=204
)
def change_password(
    request: ChangePasswordRequest,
    session: UserSession = Depends(get_current_session),
    service: UserService = Depends(get_user_service)
) -> Response:
    """Ändert das Passwort des angemeldeten Benutzers.

    Test:
        - Ein gültiges neues Passwort wird gespeichert.
        - Ein falsches aktuelles Passwort führt
          zu HTTP 403.
        - Andere Benutzersitzungen werden beendet.
        - Die aktuelle Sitzung bleibt erhalten.
    """
    try:
        service.change_password(
            session.user_id,
            request.current_password,
            request.new_password,
            request.password_confirmation,
            session.session_id
        )

        service.db.commit()

        return Response(
            status_code=204
        )

    except PermissionError:

        service.db.rollback()

        raise HTTPException(
            status_code=403,
            detail="Das aktuelle Passwort ist falsch."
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


@router.delete(
    "/me",
    status_code=204
)
def delete_account(
    request: DeleteUserRequest,
    user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service)
) -> Response:
    """Löscht das angemeldete Benutzerkonto.

    Test:
        - Das richtige Passwort ermöglicht
          die Kontolöschung.
        - Ein falsches Passwort führt zu HTTP 403.
        - Zugehörige Benutzerdaten werden gelöscht.
        - Andere Benutzer bleiben unverändert.
    """
    try:
        service.delete_user(
            user.user_id,
            request.password
        )

        service.db.commit()

        return Response(
            status_code=204
        )

    except PermissionError:

        service.db.rollback()

        raise HTTPException(
            status_code=403,
            detail="Das eingegebene Passwort ist falsch."
        ) from None

    except Exception:

        service.db.rollback()

        raise


# End of module
