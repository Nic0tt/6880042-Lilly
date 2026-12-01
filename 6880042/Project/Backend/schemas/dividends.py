
"""Modulbeschreibung

    Dieses Modul definiert die Antwortmodelle
    für die Dividendenübersicht.

    author: Lilly Dürr
    date: 2026-11-16
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-045.

from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel


class DividendContributionResponse(BaseModel):
    """Definiert den Dividendenbeitrag eines Unternehmens.

    Test:
        - Ein vollständiger Dividendenbeitrag
          wird akzeptiert.
        - Fehlende Dividendeninformationen
          werden durch None dargestellt.
        - Prozentuale Beiträge werden als
          Decimal verarbeitet.
    """

    stock_id: int

    company_name: str

    ticker: str

    quantity: int

    dividend_frequency: str | None

    annual_dividend_per_share: Decimal | None

    net_dividend: Decimal | None

    contribution_percentage: Decimal | None

    dividend_updated: datetime | None


class DividendResponse(BaseModel):
    """Definiert die vollständige Dividendenübersicht.

    Test:
        - Die drei vorgesehenen Zeiträume
          werden akzeptiert.
        - Ein ungültiger Zeitraum wird abgelehnt.
        - Ein leeres Portfolio besitzt eine
          leere Beitragsliste.
        - Unbekannte Dividendeneinnahmen
          werden durch None dargestellt.
    """

    period: Literal[
        "MONTHLY",
        "QUARTERLY",
        "YEARLY"
    ]

    annual_gross_dividends: Decimal | None

    annual_net_dividends: Decimal | None

    monthly_net_dividends: Decimal | None

    quarterly_net_dividends: Decimal | None

    dividend_data_current: bool

    contributions: list[DividendContributionResponse]


# End of module
