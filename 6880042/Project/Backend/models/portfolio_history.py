
""" Modulbeschreibung

    Definiert das Datenbankmodell für historische
    Portfoliowerte der Anwendung DividendLife.
    Die gespeicherten Werte dienen der Darstellung
    der Portfolioentwicklung eines Benutzers.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-013.

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Text,
    text
)
from sqlalchemy.orm import Mapped, mapped_column

from Backend.database import Base
from Backend.database_types import MoneyType


class PortfolioHistory(Base):
    """Repräsentiert einen historischen Portfoliowert.

    Attributes:
        portfolio_history_id (int): Eindeutige ID
            des historischen Eintrags.
        user_id (int): ID des zugehörigen Benutzers.
        portfolio_value (Decimal): Gesamtwert der
            gehaltenen Aktien in Euro.
        recorded_at (datetime): Tatsächlicher
            Erfassungszeitpunkt in UTC.
        recording_type (str): Grund der Erfassung
            (INITIAL, DAILY, BUY oder SELL).
    """

    __tablename__ = "portfolio_history"

    __table_args__ = (
        CheckConstraint(
            "portfolio_value >= 0",
            name="ck_portfolio_history_value"
        ),
        CheckConstraint(
            "recording_type IN ('INITIAL', 'DAILY', 'BUY', 'SELL')",
            name="ck_portfolio_history_type"
        ),
        Index(
            "ix_portfolio_history_user_recorded",
            "user_id",
            "recorded_at"
        ),
        Index(
            "uq_portfolio_history_daily",
            "user_id",
            text("date(recorded_at)"),
            unique=True,
            sqlite_where=text("recording_type = 'DAILY'")
        ),
        {"sqlite_autoincrement": True}
    )

    portfolio_history_id: Mapped[int] = mapped_column(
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

    portfolio_value: Mapped[Decimal] = mapped_column(
        MoneyType(),
        nullable=False
    )

    recorded_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False
    )

    recording_type: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )


# End of module
