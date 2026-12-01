
""" Modulbeschreibung

    Definiert das Datenbankmodell für monatliche Ausgaben
    der Anwendung DividendLife. Die Ausgaben werden einem
    Benutzer zugeordnet und dienen der Berechnung des
    Deckungsgrades durch erwartete Dividendeneinnahmen.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-011.

from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Integer,
    Text,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from Backend.database import Base
from Backend.database_types import MoneyType


class Expense(Base):
    """Repräsentiert eine monatliche Ausgabe eines Benutzers.

    Attributes:
        expense_id (int): Eindeutige ID der Ausgabe.
        user_id (int): ID des zugehörigen Benutzers.
        expense_name (str): Bezeichnung der Ausgabe.
        monthly_amount (Decimal): Monatlicher Ausgabenbetrag
            in Euro.
    """

    __tablename__ = "expenses"

    __table_args__ = (
        CheckConstraint(
            "monthly_amount > 0",
            name="ck_expenses_monthly_amount"
        ),
        UniqueConstraint(
            "user_id",
            "expense_name",
            name="uq_expenses_user_name"
        ),
        {"sqlite_autoincrement": True}
    )

    expense_id: Mapped[int] = mapped_column(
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
        nullable=False
    )

    expense_name: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    monthly_amount: Mapped[Decimal] = mapped_column(
        MoneyType(),
        nullable=False
    )


# End of module
