
"""Modulbeschreibung

    Dieses Modul stellt den API-Endpunkt
    für die Dividendenübersicht bereit.

    author: Lilly Dürr
    date: 2026-11-16
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-045.

from decimal import Decimal
from typing import Literal

from fastapi import (
    APIRouter,
    Depends,
    Query
)

from sqlalchemy.orm import Session

from Backend.database import get_db

from Backend.api.dependencies import get_current_user
from Backend.api.stocks import to_utc_datetime

from Backend.models.user import User

from Backend.services.stock_service import StockService
from Backend.services.portfolio_service import PortfolioService
from Backend.services.expense_service import ExpenseService
from Backend.services.dividend_service import DividendService

from Backend.schemas.dividends import (
    DividendResponse,
    DividendContributionResponse
)


router = APIRouter(
    prefix="/portfolio",
    tags=["Dividenden"]
)


def get_dividend_service(
    db: Session = Depends(get_db)
) -> DividendService:
    """Erstellt den DividendService.

    Test:
        - Alle benötigten Serviceklassen
          werden bereitgestellt.
        - Alle Serviceklassen verwenden
          dieselbe Datenbanksitzung.
    """
    return DividendService(
        PortfolioService(db),
        StockService(db),
        ExpenseService(db)
    )


def calculate_contribution_percentage(
    net_dividend: Decimal | None,
    total_net_dividends: Decimal | None
) -> Decimal | None:
    """Berechnet den prozentualen Dividendenbeitrag.

    Test:
        - 20 Euro von insgesamt 100 Euro
          ergeben einen Beitrag von 20 Prozent.
        - Bei unbekannten Einnahmen wird
          None zurückgegeben.
        - Bei Gesamteinnahmen von null wird
          None zurückgegeben.
    """
    if (
        net_dividend is None
        or total_net_dividends is None
        or total_net_dividends == 0
    ):

        return None

    return (
        net_dividend
        / total_net_dividends
        * 100
    )


@router.get(
    "/dividends",
    response_model=DividendResponse
)
def get_dividends(
    period: Literal[
        "MONTHLY",
        "QUARTERLY",
        "YEARLY"
    ] = Query("MONTHLY"),

    user: User = Depends(get_current_user),

    service: DividendService = Depends(
        get_dividend_service
    )
) -> DividendResponse:
    """Liefert die Dividendenübersicht eines Benutzers.

    Test:
        - Monatliche Dividendeneinnahmen
          werden korrekt dargestellt.
        - Vierteljährliche und jährliche
          Dividendeneinnahmen werden dargestellt.
        - Ein ungültiger Zeitraum führt zu HTTP 422.
        - Fehlende Dividendeninformationen
          werden durch None dargestellt.
        - Fremde Aktienbestände werden
          nicht berücksichtigt.
    """
    user_id = user.user_id

    annual_gross = (
        service.calculate_annual_gross_dividends(
            user_id
        )
    )

    annual_net = (
        service.calculate_annual_net_dividends(
            user_id
        )
    )

    monthly_net = (
        service.calculate_monthly_net_dividends(
            user_id
        )
    )

    quarterly_net = (
        service.calculate_quarterly_net_dividends(
            user_id
        )
    )

    totals = {
        "MONTHLY": monthly_net,
        "QUARTERLY": quarterly_net,
        "YEARLY": annual_net
    }

    selected_total = totals[period]

    overview = service.get_dividend_overview(
        user_id,
        period
    )

    contributions = []

    for entry in overview:

        contributions.append(
            DividendContributionResponse(
                stock_id=entry["stock_id"],

                company_name=entry["company_name"],

                ticker=entry["ticker"],

                quantity=entry["quantity"],

                dividend_frequency=(
                    entry["dividend_frequency"]
                ),

                annual_dividend_per_share=(
                    entry["annual_dividend_per_share"]
                ),

                net_dividend=entry["net_dividend"],

                contribution_percentage=(
                    calculate_contribution_percentage(
                        entry["net_dividend"],
                        selected_total
                    )
                ),

                dividend_updated=to_utc_datetime(
                    entry["dividend_updated"]
                )
            )
        )

    dividend_data_current = all(
        entry["dividend_is_current"]
        and entry["annual_dividend_per_share"] is not None
        for entry in overview
    )

    return DividendResponse(
        period=period,

        annual_gross_dividends=annual_gross,

        annual_net_dividends=annual_net,

        monthly_net_dividends=monthly_net,

        quarterly_net_dividends=quarterly_net,

        dividend_data_current=dividend_data_current,

        contributions=contributions
    )


# End of module
