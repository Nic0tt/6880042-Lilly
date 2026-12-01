
""" Modulbeschreibung

    Definiert das Datenbankmodell für Aktientransaktionen
    der Anwendung DividendLife. Das Modell speichert
    durchgeführte Aktienkäufe und Aktienverkäufe sowie
    die zugehörigen Handelsinformationen.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-010.

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Text
)
from sqlalchemy.orm import Mapped, mapped_column

from Backend.database import Base
from Backend.database_types import MoneyType


class Transaction(Base):
    """Repräsentiert einen Aktienkauf oder Aktienverkauf.

    Attributes:
        transaction_id (int): Eindeutige Transaktions-ID.
        position_id (int): ID der zugehörigen Kaufposition.
        transaction_type (str): Art der Transaktion
            (BUY oder SELL).
        transaction_date (datetime): Zeitpunkt der
            Transaktion in UTC.
        quantity (int): Anzahl der gehandelten Aktien.
        transaction_price (Decimal): Preis pro Aktie
            zum Zeitpunkt der Transaktion.
        total_amount (Decimal): Gesamtbetrag der Transaktion.
    """

    __tablename__ = "transactions"

    __table_args__ = (
        CheckConstraint(
            "transaction_type IN ('BUY', 'SELL')",
            name="ck_transactions_type"
        ),
        CheckConstraint(
            "quantity > 0",
            name="ck_transactions_quantity"
        ),
        CheckConstraint(
            "transaction_price > 0",
            name="ck_transactions_price"
        ),
        CheckConstraint(
            "total_amount > 0",
            name="ck_transactions_total_amount"
        ),
        CheckConstraint(
            "total_amount = quantity * transaction_price",
            name="ck_transactions_amount_calculation"
        ),
        {"sqlite_autoincrement": True}
    )

    transaction_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    position_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "portfolio_positions.position_id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    transaction_type: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    transaction_date: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False
    )

    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    transaction_price: Mapped[Decimal] = mapped_column(
        MoneyType(),
        nullable=False
    )

    total_amount: Mapped[Decimal] = mapped_column(
        MoneyType(),
        nullable=False
    )


# End of module
