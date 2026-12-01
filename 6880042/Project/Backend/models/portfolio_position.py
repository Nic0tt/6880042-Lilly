
""" Modulbeschreibung

    Definiert das Datenbankmodell für einzelne Kaufpositionen
    der Anwendung DividendLife. Jede Position verbindet einen
    Benutzer mit einer Aktie und speichert die Informationen
    des ursprünglichen Aktienkaufs.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-009

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer
)
from sqlalchemy.orm import Mapped, mapped_column

from Backend.database import Base
from Backend.database_types import MoneyType


class PortfolioPosition(Base):
    """Repräsentiert eine einzelne Kaufposition eines Benutzers.

    Attributes:
        position_id (int): Eindeutige ID der Kaufposition.
        user_id (int): ID des zugehörigen Benutzers.
        stock_id (int): ID der zugehörigen Aktie.
        purchase_date (datetime): Zeitpunkt des Kaufs in UTC.
        original_quantity (int): Ursprünglich gekaufte Anzahl.
        remaining_quantity (int): Noch vorhandene Aktienanzahl.
        purchase_price (Decimal): Ursprünglicher Kaufpreis
            pro Aktie.
    """

    __tablename__ = "portfolio_positions"

    __table_args__ = (
        CheckConstraint(
            "original_quantity > 0",
            name="ck_positions_original_quantity"
        ),
        CheckConstraint(
            "remaining_quantity >= 0",
            name="ck_positions_remaining_quantity"
        ),
        CheckConstraint(
            "remaining_quantity <= original_quantity",
            name="ck_positions_quantity_limit"
        ),
        CheckConstraint(
            "purchase_price > 0",
            name="ck_positions_purchase_price"
        ),
        {"sqlite_autoincrement": True}
    )

    position_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "users.user_id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    stock_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "stocks.stock_id",
            ondelete="RESTRICT"
        ),
        nullable=False,
        index=True
    )

    purchase_date: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False
    )

    original_quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    remaining_quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    purchase_price: Mapped[Decimal] = mapped_column(
        MoneyType(),
        nullable=False
    )


# End of module
