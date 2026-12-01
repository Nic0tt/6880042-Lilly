
""" Modulbeschreibung

    Definiert das Datenbankmodell für Aktien der Anwendung
    DividendLife. Das Modell speichert zentrale Aktienkurse,
    Dividendeninformationen und den Aktualisierungsstatus.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-007.

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Integer,
    Text
)
from sqlalchemy.orm import Mapped, mapped_column

from Backend.database import Base
from Backend.database_types import MoneyType


class Stock(Base):
    """Repräsentiert eine Aktie der Anwendung.

    Attributes:
        stock_id (int): Eindeutige Aktien-ID.
        company_name (str): Name des Unternehmens.
        ticker (str): Eindeutiges Aktiensymbol.
        current_price (Decimal | None): Aktueller Aktienkurs.
        previous_close (Decimal | None): Vorheriger Schlusskurs.
        annual_dividend (Decimal | None): Jährliche Dividende
            pro Aktie.
        dividend_frequency (str | None): Häufigkeit der
            Dividendenausschüttung.
        last_updated (datetime | None): Zeitpunkt der letzten
            erfolgreichen Kursaktualisierung in UTC.
        dividend_updated (datetime | None): Zeitpunkt der
            letzten erfolgreichen Dividendenaktualisierung
            in UTC.
        price_update_successful (bool): Status der letzten
            Kursaktualisierung.
    """

    __tablename__ = "stocks"

    __table_args__ = (
        CheckConstraint(
            "current_price > 0",
            name="ck_stocks_current_price"
        ),
        CheckConstraint(
            "previous_close > 0",
            name="ck_stocks_previous_close"
        ),
        CheckConstraint(
            "annual_dividend >= 0",
            name="ck_stocks_annual_dividend"
        ),
        CheckConstraint(
            "price_update_successful IN (0, 1)",
            name="ck_stocks_price_update_successful"
        ),
        {"sqlite_autoincrement": True}
    )

    stock_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    company_name: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    ticker: Mapped[str] = mapped_column(
        Text,
        unique=True,
        nullable=False
    )

    current_price: Mapped[Decimal | None] = mapped_column(
        MoneyType(),
        nullable=True
    )

    previous_close: Mapped[Decimal | None] = mapped_column(
        MoneyType(),
        nullable=True
    )

    annual_dividend: Mapped[Decimal | None] = mapped_column(
        MoneyType(),
        nullable=True
    )

    dividend_frequency: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    last_updated: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True
    )

    dividend_updated: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True
    )

    price_update_successful: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="0",
        nullable=False
    )


# End of module
