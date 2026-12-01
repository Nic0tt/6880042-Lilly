
""" Modulbeschreibung

    Definiert das Datenbankmodell für die Benutzer der
    Anwendung DividendLife. Das Modell speichert persönliche
    Benutzerdaten, Anmeldedaten und das virtuelle Guthaben.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-006

from datetime import date
from decimal import Decimal

from sqlalchemy import CheckConstraint, Date, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from Backend.database import Base
from Backend.database_types import MoneyType


class User(Base):
    """Repräsentiert einen Benutzer der Anwendung.

    Attributes:
        user_id (int): Eindeutige Benutzer-ID.
        full_name (str): Vollständiger Name des Benutzers.
        birth_date (date): Geburtsdatum des Benutzers.
        username (str): Eindeutiger Benutzername.
        password_hash (str): Hashwert des Passworts.
        cash_balance (Decimal): Aktuelles virtuelles Guthaben.
        starting_capital (Decimal): Ursprüngliches Startkapital.
    """

    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            "cash_balance >= 0",
            name="ck_users_cash_balance"
        ),
        CheckConstraint(
            "starting_capital > 0",
            name="ck_users_starting_capital"
        ),
        {"sqlite_autoincrement": True}
    )

    user_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    full_name: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    birth_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    username: Mapped[str] = mapped_column(
        Text(collation="NOCASE"),
        unique=True,
        nullable=False
    )

    password_hash: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    cash_balance: Mapped[Decimal] = mapped_column(
        MoneyType(),
        nullable=False
    )

    starting_capital: Mapped[Decimal] = mapped_column(
        MoneyType(),
        nullable=False
    )


# End of module
