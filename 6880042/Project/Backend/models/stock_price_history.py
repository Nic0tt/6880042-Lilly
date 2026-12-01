
""" Modulbeschreibung

    Definiert das Datenbankmodell für historische
    Aktienkurse der Anwendung DividendLife.
    Die gespeicherten Kurse dienen der Darstellung
    und Berechnung historischer Aktienkursentwicklungen.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung# Siehe KI-Log: KI-012.

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from Backend.database import Base
from Backend.database_types import MoneyType


class StockPriceHistory(Base):
    """Repräsentiert einen historischen Aktienkurseintrag.

    Attributes:
        history_id (int): Eindeutige ID des Kurseintrags.
        stock_id (int): ID der zugehörigen Aktie.
        price (Decimal): Erfasster Aktienkurs in Euro.
        recorded_at (datetime): Tatsächlicher Zeitpunkt
            der Kurserfassung in UTC.
        scheduled_at (datetime): Geplanter Zeitpunkt
            der Kurserfassung in UTC.
    """

    __tablename__ = "stock_price_history"

    __table_args__ = (
        CheckConstraint(
            "price > 0",
            name="ck_stock_history_price"
        ),
        UniqueConstraint(
            "stock_id",
            "scheduled_at",
            name="uq_stock_history_scheduled"
        ),
        {"sqlite_autoincrement": True}
    )

    history_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    stock_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "stocks.stock_id",
            ondelete="RESTRICT"
        ),
        nullable=False
    )

    price: Mapped[Decimal] = mapped_column(
        MoneyType(),
        nullable=False
    )

    recorded_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False
    )

    scheduled_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False
    )


# End of module
