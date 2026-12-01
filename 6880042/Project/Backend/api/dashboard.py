
"""Modulbeschreibung

    Dieses Modul stellt die API-Endpunkte
    für das Dashboard und die historischen
    Portfoliowerte bereit.

    author: Lilly Dürr
    date: 2026-11-16
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-046.

from fastapi import (
    APIRouter,
    Depends
)

from sqlalchemy.orm import Session

from Backend.database import get_db

from Backend.api.dependencies import get_current_user
from Backend.api.stocks import to_utc_datetime

from Backend.models.user import User

from Backend.services.bank_service import BankService
from Backend.services.stock_service import StockService
from Backend.services.portfolio_service import PortfolioService
from Backend.services.expense_service import ExpenseService
from Backend.services.dividend_service import DividendService

from Backend.schemas.dashboard import (
    DashboardResponse,
    PortfolioHistoryResponse
)


router = APIRouter(
    tags=["Dashboard"]
)


@router.get(
    "/dashboard",
    response_model=DashboardResponse
)
def get_dashboard(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> DashboardResponse:
    """Liefert die zentralen Finanzkennzahlen.

    Test:
        - Ein neuer Benutzer besitzt das
          vorgesehene Startguthaben.
        - Der Depotwert wird korrekt berechnet.
        - Nicht realisierte Gewinne und
          Verluste werden korrekt dargestellt.
        - Investiertes Kapital und die Summe der realisierten
          Gewinne und Verluste werden berechnet.
        - Die erwartete monatliche Nettodividende wird
          angezeigt, unbekannte Dividenden als None.
        - Der Deckungsgrad wird berechnet.
        - Fehlende Ausgaben führen zu einem
          nicht berechenbaren Deckungsgrad.
        - Veraltete Kursinformationen werden
          durch das Aktualitätsattribut angezeigt.
        - Fremde Portfolios werden nicht
          berücksichtigt.
    """
    user_id = user.user_id

    bank_service = BankService(db)

    stock_service = StockService(db)

    portfolio_service = PortfolioService(db)

    expense_service = ExpenseService(db)

    dividend_service = DividendService(
        portfolio_service,
        stock_service,
        expense_service
    )

    positions = portfolio_service.get_portfolio_positions(
        user_id
    )

    stock_ids = {
        position.stock_id
        for position in positions
    }

    stock_data_current = all(
        stock_service.is_stock_data_current(
            stock_id
        )
        for stock_id in stock_ids
    )

    dividend_overview = (
        dividend_service.get_dividend_overview(
            user_id,
            "MONTHLY"
        )
    )

    dividend_data_current = all(
        entry["dividend_is_current"]
        and entry["annual_dividend_per_share"] is not None
        for entry in dividend_overview
    )

    return DashboardResponse(
        cash_balance=bank_service.get_balance(
            user_id
        ),

        invested_capital=(
            portfolio_service.calculate_invested_capital(
                user_id
            )
        ),

        portfolio_value=(
            portfolio_service.calculate_portfolio_value(
                user_id
            )
        ),

        unrealized_profit_loss=(
            portfolio_service.calculate_unrealized_profit_loss(
                user_id
            )
        ),

        unrealized_profit_loss_percentage=(
            portfolio_service.calculate_unrealized_profit_loss_percentage(
                user_id
            )
        ),

        realized_profit_loss=(
            portfolio_service.calculate_total_realized_profit_loss(
                user_id
            )
        ),

        monthly_net_dividends=(
            dividend_service.calculate_monthly_net_dividends(
                user_id
            )
        ),

        coverage_ratio=(
            dividend_service.calculate_coverage_ratio(
                user_id
            )
        ),

        stock_data_current=stock_data_current,

        dividend_data_current=dividend_data_current,

        total_monthly_expenses=(
            expense_service.calculate_total_monthly_expenses(
                user_id
            )
        )
    )


@router.get(
    "/portfolio/history",
    response_model=list[PortfolioHistoryResponse]
)
def get_portfolio_history(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> list[PortfolioHistoryResponse]:
    """Liefert die historischen Portfoliowerte.

    Test:
        - Der INITIAL-Eintrag eines neuen
          Benutzers wird zurückgegeben.
        - Kauf- und Verkaufseinträge werden
          zurückgegeben.
        - Historische Werte werden chronologisch
          sortiert dargestellt.
        - Fremde historische Werte werden
          nicht zurückgegeben.
        - Zeitpunkte werden als UTC-Zeit
          ausgegeben.
    """
    service = PortfolioService(db)

    history = service.get_portfolio_history(
        user.user_id
    )

    return [
        PortfolioHistoryResponse(
            portfolio_value=entry.portfolio_value,

            recorded_at=to_utc_datetime(
                entry.recorded_at
            ),

            recording_type=entry.recording_type
        )
        for entry in history
    ]


# End of module
