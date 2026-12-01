
"""Modulbeschreibung

    Dieses Modul definiert die Antwortmodelle
    für das Dashboard und die Portfoliohistorie.

    author: Lilly Dürr
    date: 2026-11-16
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-046.

from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel


class DashboardResponse(BaseModel):
    """Definiert die zentralen Dashboard-Kennzahlen.

    Test:
        - Vollständige Dashboard-Daten werden
          akzeptiert.
        - Unbekannte Portfoliowerte werden
          durch None dargestellt.
        - Ein Deckungsgrad über 100 Prozent
          wird akzeptiert.
        - Geldbeträge werden als Decimal
          verarbeitet.
        - Investiertes Kapital, realisierter Gewinn und
          erwartete monatliche Nettodividende sind enthalten.
        - Eine unbekannte Dividende wird durch None
          dargestellt.
    """

    cash_balance: Decimal

    invested_capital: Decimal

    portfolio_value: Decimal | None

    unrealized_profit_loss: Decimal | None

    unrealized_profit_loss_percentage: Decimal | None

    realized_profit_loss: Decimal

    monthly_net_dividends: Decimal | None

    coverage_ratio: Decimal | None

    stock_data_current: bool

    dividend_data_current: bool

    total_monthly_expenses: Decimal


class PortfolioHistoryResponse(BaseModel):
    """Definiert einen historischen Portfoliowert.

    Test:
        - Ein historischer Portfoliowert
          wird akzeptiert.
        - INITIAL, BUY, SELL und DAILY
          werden als Speicheranlass akzeptiert.
        - Ein unbekannter Speicheranlass
          wird abgelehnt.
        - Der Erfassungszeitpunkt wird
          als datetime verarbeitet.
    """

    portfolio_value: Decimal

    recorded_at: datetime

    recording_type: Literal[
        "INITIAL",
        "BUY",
        "SELL",
        "DAILY"
    ]


# End of module
