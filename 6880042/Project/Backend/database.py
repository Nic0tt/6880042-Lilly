
""" Modulbeschreibung

    Stellt die Verbindung zur SQLite-Datenbank der Anwendung
    DividendLife her und verwaltet Datenbanksitzungen sowie
    die gemeinsame Basis der Datenbankmodelle.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-004.

from collections.abc import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.engine import URL
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from Backend.config import CONFIG, PROJECT_DIR


DATABASE_PATH = PROJECT_DIR / CONFIG["database_path"]
DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

DATABASE_URL = URL.create(
    drivername="sqlite",
    database=str(DATABASE_PATH)
)


engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False,
        "autocommit": False
    }
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)


class Base(DeclarativeBase):
    """Basisklasse aller SQLAlchemy-Datenbankmodelle."""

    pass


@event.listens_for(engine, "connect")
def enable_foreign_keys(
    dbapi_connection,
    connection_record
) -> None:
    """Aktiviert Fremdschlüsselprüfungen für SQLite.

    Args:
        dbapi_connection: SQLite-Datenbankverbindung.
        connection_record: SQLAlchemy-Verbindungsobjekt.

    Test:
        - PRAGMA foreign_keys liefert den Wert 1.
        - Ein ungültiger Fremdschlüssel führt zu
          einem IntegrityError.
        - Der ursprüngliche Autocommit-Modus
          bleibt nach der Aktivierung erhalten.
    """
    previous_autocommit = dbapi_connection.autocommit

    dbapi_connection.autocommit = True

    try:
        cursor = dbapi_connection.cursor()

        try:
            cursor.execute("PRAGMA foreign_keys=ON")
        finally:
            cursor.close()

    finally:
        dbapi_connection.autocommit = previous_autocommit


def get_db() -> Generator[Session, None, None]:
    """Stellt eine Datenbanksitzung bereit.

    Die Sitzung wird nach ihrer Verwendung geschlossen.

    Yields:
        Session: Eine SQLAlchemy-Datenbanksitzung.

    Test:
        - Beim Aufruf des Generators wird eine verwendbare
          SQLAlchemy-Session bereitgestellt.
        - Beim Beenden des Generators wird die bereitgestellte
          Session geschlossen.
    """
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()

def init_db() -> None:
    """Erstellt alle registrierten Datenbanktabellen.

    Bereits vorhandene Tabellen bleiben erhalten.

    Returns:
        None

    Test:
        - Bei einer neuen Datenbank werden alle acht
          registrierten Datenbanktabellen erstellt.
        - Bei einem erneuten Aufruf bleiben vorhandene
          Tabellen und ihre Daten erhalten.
    """
    # Die Importe registrieren die Modelle an Base.metadata. Ohne sie
    # erstellt create_all() keine Tabellen (daher noqa: F401).
    from Backend.models.user import User  # noqa: F401
    from Backend.models.stock import Stock  # noqa: F401
    from Backend.models.portfolio_position import (  # noqa: F401
        PortfolioPosition
    )
    from Backend.models.transaction import Transaction  # noqa: F401
    from Backend.models.expense import Expense  # noqa: F401
    from Backend.models.stock_price_history import (  # noqa: F401
        StockPriceHistory
    )
    from Backend.models.portfolio_history import (  # noqa: F401
        PortfolioHistory
    )
    from Backend.models.user_session import UserSession  # noqa: F401

    Base.metadata.create_all(bind=engine)


# End of module
