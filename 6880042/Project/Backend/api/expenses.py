
"""Modulbeschreibung

    Dieses Modul stellt die API-Endpunkte
    zur Verwaltung monatlicher Ausgaben bereit.

    author: Lilly Dürr
    date: 2026-11-16
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-045.

from fastapi import (
    APIRouter,
    Depends,
    Path,
    Response
)

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from Backend.database import get_db

from Backend.api.dependencies import get_current_user
from Backend.api.portfolio import build_error_response

from Backend.models.user import User

from Backend.services.expense_service import ExpenseService

from Backend.schemas.expenses import (
    ExpenseRequest,
    ExpenseResponse,
    ExpenseOverviewResponse
)


router = APIRouter(
    prefix="/expenses",
    tags=["Ausgaben"]
)


@router.get(
    "",
    response_model=ExpenseOverviewResponse
)
def get_expenses(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> ExpenseOverviewResponse:
    """Liefert alle monatlichen Ausgaben.

    Test:
        - Alle eigenen Ausgaben werden angezeigt.
        - Die Gesamtsumme wird korrekt berechnet.
        - Ohne Ausgaben wird eine leere Liste
          mit der Gesamtsumme null zurückgegeben.
        - Fremde Ausgaben werden nicht angezeigt.
    """
    service = ExpenseService(db)

    expenses = service.get_expenses(
        user.user_id
    )

    return ExpenseOverviewResponse(
        expenses=[
            ExpenseResponse.model_validate(
                expense
            )
            for expense in expenses
        ],

        total_monthly_expenses=(
            service.calculate_total_monthly_expenses(
                user.user_id
            )
        )
    )


@router.post(
    "",
    response_model=ExpenseResponse,
    status_code=201
)
def add_expense(
    request: ExpenseRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Erstellt eine neue monatliche Ausgabe.

    Test:
        - Eine gültige Ausgabe führt zu HTTP 201.
        - Eine doppelte Bezeichnung führt
          zu HTTP 409.
        - Ungültige Eingaben werden abgelehnt.
        - Bei einem Fehler werden Änderungen
          zurückgesetzt.
    """
    service = ExpenseService(db)

    try:

        expense = service.add_expense(
            user.user_id,
            request.expense_name,
            request.monthly_amount
        )

        response = ExpenseResponse.model_validate(
            expense
        )

        db.commit()

        return response

    except IntegrityError:

        db.rollback()

        return build_error_response(
            status_code=409,
            error_code="EXPENSE_NAME_EXISTS",
            message=(
                "Eine Ausgabe mit dieser "
                "Bezeichnung ist bereits vorhanden."
            )
        )

    except ValueError:

        db.rollback()

        existing_expenses = service.get_expenses(
            user.user_id
        )

        if any(
            expense.expense_name
            == request.expense_name.strip()
            for expense in existing_expenses
        ):

            return build_error_response(
                status_code=409,
                error_code="EXPENSE_NAME_EXISTS",
                message=(
                    "Eine Ausgabe mit dieser "
                    "Bezeichnung ist bereits vorhanden."
                )
            )

        return build_error_response(
            status_code=422,
            error_code="VALIDATION_ERROR",
            message=(
                "Die eingegebenen Ausgabendaten "
                "sind ungültig."
            )
        )

    except Exception:

        db.rollback()

        raise


@router.put(
    "/{expense_id}",
    response_model=ExpenseResponse
)
def update_expense(
    request: ExpenseRequest,

    expense_id: int = Path(
        gt=0,
        le=2**63 - 1
    ),

    user: User = Depends(get_current_user),

    db: Session = Depends(get_db)
):
    """Bearbeitet eine vorhandene monatliche Ausgabe.

    Test:
        - Eine eigene Ausgabe wird aktualisiert.
        - Eine fremde Ausgabe führt zu HTTP 404.
        - Eine doppelte Bezeichnung führt
          zu HTTP 409.
        - Ungültige Beträge werden abgelehnt.
    """
    service = ExpenseService(db)

    try:

        expense = service.update_expense(
            user.user_id,
            expense_id,
            request.expense_name,
            request.monthly_amount
        )

        response = ExpenseResponse.model_validate(
            expense
        )

        db.commit()

        return response

    except LookupError:

        db.rollback()

        return build_error_response(
            status_code=404,
            error_code="EXPENSE_NOT_FOUND",
            message="Die Ausgabe wurde nicht gefunden."
        )

    except IntegrityError:

        db.rollback()

        return build_error_response(
            status_code=409,
            error_code="EXPENSE_NAME_EXISTS",
            message=(
                "Eine Ausgabe mit dieser "
                "Bezeichnung ist bereits vorhanden."
            )
        )

    except ValueError:

        db.rollback()

        existing_expenses = service.get_expenses(
            user.user_id
        )

        if any(
            expense.expense_id != expense_id
            and expense.expense_name
            == request.expense_name.strip()
            for expense in existing_expenses
        ):

            return build_error_response(
                status_code=409,
                error_code="EXPENSE_NAME_EXISTS",
                message=(
                    "Eine Ausgabe mit dieser "
                    "Bezeichnung ist bereits vorhanden."
                )
            )

        return build_error_response(
            status_code=422,
            error_code="VALIDATION_ERROR",
            message=(
                "Die eingegebenen Ausgabendaten "
                "sind ungültig."
            )
        )

    except Exception:

        db.rollback()

        raise


@router.delete(
    "/{expense_id}",
    status_code=204
)
def delete_expense(
    expense_id: int = Path(
        gt=0,
        le=2**63 - 1
    ),

    user: User = Depends(get_current_user),

    db: Session = Depends(get_db)
):
    """Löscht eine monatliche Ausgabe.

    Test:
        - Eine eigene Ausgabe wird gelöscht.
        - Eine erfolgreiche Löschung liefert
          HTTP 204 ohne Antwortinhalt.
        - Eine fremde Ausgabe führt zu HTTP 404.
        - Eine unbekannte Ausgabe führt
          zu HTTP 404.
    """
    service = ExpenseService(db)

    try:

        service.delete_expense(
            user.user_id,
            expense_id
        )

        db.commit()

        return Response(
            status_code=204
        )

    except LookupError:

        db.rollback()

        return build_error_response(
            status_code=404,
            error_code="EXPENSE_NOT_FOUND",
            message="Die Ausgabe wurde nicht gefunden."
        )

    except Exception:

        db.rollback()

        raise


# End of module
