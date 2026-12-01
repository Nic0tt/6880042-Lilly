
"""Modulbeschreibung

    Dieses Modul definiert die Pydantic-Schemas
    für Aktieninformationen und historische
    Aktienkursentwicklungen.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-041.

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class StockResponse(BaseModel):
    """Definiert die Antwort mit Aktieninformationen.

    Test:
        - Vollständige Aktieninformationen werden
          akzeptiert.
        - Fehlende Kursinformationen können
          durch None dargestellt werden.
        - Fehlende Dividendeninformationen
          können durch None dargestellt werden.
        - Decimal-Werte werden als Zeichenketten
          serialisiert.
    """

    stock_id: int

    company_name: str

    ticker: str

    current_price: Decimal | None

    previous_close: Decimal | None

    price_change: Decimal | None

    price_change_percentage: Decimal | None

    annual_dividend: Decimal | None

    dividend_yield: Decimal | None

    dividend_frequency: str | None

    last_updated: datetime | None

    dividend_updated: datetime | None

    price_update_successful: bool

    stock_data_current: bool


class StockHistoryResponse(BaseModel):
    """Definiert einen historischen Aktienkurseintrag.

    Test:
        - Ein historischer Aktienkurs wird akzeptiert.
        - Eine negative prozentuale Entwicklung
          wird akzeptiert.
        - Fehlende Pflichtattribute werden abgelehnt.
        - Der Erfassungszeitpunkt wird im
          ISO-8601-Format serialisiert.
    """

    recorded_at: datetime

    price: Decimal

    performance_percentage: Decimal


# End of module
