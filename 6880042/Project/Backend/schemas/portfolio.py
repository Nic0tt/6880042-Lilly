
"""Modulbeschreibung

    Dieses Modul definiert die Pydantic-Schemas
    für die Portfolioübersicht, Kaufpositionen,
    Aktienkäufe, Aktienverkäufe und Transaktionen.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-042.

from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from Backend.schemas.stocks import StockResponse


class BuyStockRequest(BaseModel):
    """Definiert die Eingabedaten eines Aktienkaufs.

    Test:
        - Eine gültige Aktien-ID, Anzahl und
          ein gültiger Kurs werden akzeptiert.
        - Eine negative Anzahl wird abgelehnt.
        - Eine nicht ganzzahlige Anzahl wird abgelehnt.
        - Ein Kurs mit mehr als zwei relevanten
          Nachkommastellen wird abgelehnt.
        - Eine zusätzliche Benutzer-ID wird abgelehnt.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    stock_id: int = Field(
        strict=True,
        gt=0,
        le=2**63 - 1
    )

    quantity: int = Field(
        strict=True,
        gt=0,
        le=2**63 - 1
    )

    confirmed_price: Decimal = Field(
        gt=0,
        le=Decimal("92233720368547758.07"),
        max_digits=19,
        decimal_places=2,
        allow_inf_nan=False
    )


class SellStockRequest(BaseModel):
    """Definiert die Eingabedaten eines Aktienverkaufs.

    Test:
        - Eine gültige Positions-ID, Anzahl und
          ein gültiger Kurs werden akzeptiert.
        - Eine ungültige Positions-ID wird abgelehnt.
        - Eine Anzahl von null wird abgelehnt.
        - Ein negativer Kurs wird abgelehnt.
        - Zusätzliche Attribute werden abgelehnt.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    position_id: int = Field(
        strict=True,
        gt=0,
        le=2**63 - 1
    )

    quantity: int = Field(
        strict=True,
        gt=0,
        le=2**63 - 1
    )

    confirmed_price: Decimal = Field(
        gt=0,
        le=Decimal("92233720368547758.07"),
        max_digits=19,
        decimal_places=2,
        allow_inf_nan=False
    )


class PortfolioPositionResponse(BaseModel):
    """Definiert eine einzelne Kaufposition.

    Test:
        - Eine vollständige Kaufposition wird akzeptiert.
        - Ursprüngliche und verbleibende Anzahl
          werden getrennt dargestellt.
        - Fehlende aktuelle Werte bleiben None.
        - Negative Gewinne und Verluste werden
          korrekt dargestellt.
    """

    position_id: int

    purchase_date: datetime

    original_quantity: int

    remaining_quantity: int

    purchase_price: Decimal

    original_cost: Decimal

    remaining_cost: Decimal

    current_value: Decimal | None

    unrealized_profit_loss: Decimal | None

    unrealized_profit_loss_percentage: Decimal | None


class PortfolioStockResponse(BaseModel):
    """Definiert den zusammengefassten Aktienbestand.

    Test:
        - Mehrere Kaufpositionen können
          enthalten sein.
        - Die zugehörigen Aktieninformationen
          werden eingebunden.
        - Fehlende aktuelle Werte bleiben None.
        - Die Kaufpositionen werden als Liste
          serialisiert.
    """

    stock: StockResponse

    total_quantity: int

    remaining_cost: Decimal

    current_value: Decimal | None

    unrealized_profit_loss: Decimal | None

    unrealized_profit_loss_percentage: Decimal | None

    positions: list[PortfolioPositionResponse]


class PortfolioResponse(BaseModel):
    """Definiert die vollständige Portfolioübersicht.

    Test:
        - Ein leeres Portfolio wird akzeptiert.
        - Mehrere Aktienbestände können
          enthalten sein.
        - Ein nicht berechenbarer Depotwert
          kann durch None dargestellt werden.
        - Geldbeträge werden als Zeichenketten
          serialisiert.
    """

    portfolio_value: Decimal | None

    unrealized_profit_loss: Decimal | None

    unrealized_profit_loss_percentage: Decimal | None

    stocks: list[PortfolioStockResponse]


class BuyStockInfoResponse(BaseModel):
    """Definiert die Informationen vor einem Aktienkauf.

    Test:
        - Aktieninformationen und Guthaben
          werden akzeptiert.
        - Die maximal kaufbare Anzahl kann
          null betragen.
        - Fehlende Kursinformationen bleiben None.
    """

    stock: StockResponse

    cash_balance: Decimal

    max_buyable_quantity: int


class SellStockInfoResponse(BaseModel):
    """Definiert die Informationen vor einem Aktienverkauf.

    Test:
        - Aktieninformationen und Kaufposition
          werden akzeptiert.
        - Die maximal verkaufbare Anzahl
          wird dargestellt.
        - Fehlende aktuelle Positionswerte
          bleiben None.
    """

    stock: StockResponse

    position: PortfolioPositionResponse

    max_sellable_quantity: int


class TransactionResponse(BaseModel):
    """Definiert eine abgeschlossene Transaktion.

    Test:
        - Eine Kauftransaktion wird akzeptiert.
        - Eine Verkaufstransaktion wird akzeptiert.
        - Ein ungültiger Transaktionstyp wird abgelehnt.
        - Realisierte Gewinne können negativ sein.
        - Nicht vorhandene realisierte Gewinne
          werden durch None dargestellt.
    """

    transaction_id: int

    position_id: int

    company_name: str

    ticker: str

    transaction_type: Literal["BUY", "SELL"]

    transaction_date: datetime

    quantity: int

    transaction_price: Decimal

    total_amount: Decimal

    realized_profit_loss: Decimal | None

    realized_profit_loss_percentage: Decimal | None


# End of module
