
""" Modulbeschreibung

    Definiert das Datenbankmodell für Benutzersitzungen
    der Anwendung DividendLife. Die Sitzungen dienen
    der Überprüfung angemeldeter Benutzer und ermöglichen
    die vorzeitige Ungültigkeit von Anmeldetokens.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung# Siehe KI-Log: KI-014.

from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Text
)
from sqlalchemy.orm import Mapped, mapped_column

from Backend.database import Base


class UserSession(Base):
    """Repräsentiert eine Anmeldesitzung eines Benutzers.

    Attributes:
        session_id (str): Eindeutige ID der Sitzung.
        user_id (int): ID des zugehörigen Benutzers.
        created_at (datetime): Erstellungszeitpunkt
            der Sitzung in UTC.
        expires_at (datetime): Ablaufzeitpunkt
            der Sitzung in UTC.
    """

    __tablename__ = "user_sessions"

    __table_args__ = (
        CheckConstraint(
            "expires_at > created_at",
            name="ck_user_sessions_expiration"
        ),
    )

    session_id: Mapped[str] = mapped_column(
        Text,
        primary_key=True,
        nullable=False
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

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        index=True
    )


# End of module
