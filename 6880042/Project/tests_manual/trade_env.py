"""Modulbeschreibung

    Kontrollierte Testumgebung für Handelstests.
    Stellt eine temporäre SQLite-Datenbank, simulierte
    Kursabrufe und einen TestClient bereit. Die
    produktive Datenbank wird nicht verändert und die
    Kursprüfung des Backends bleibt aktiv.

    author: Lilly Dürr
    date: 2026-11-27
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung: Implementierungsvorschlag
# Siehe KI-Log: KI-056.

import os
import sys
import tempfile
from contextlib import contextmanager
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

os.environ.setdefault("DIVIDENDLIFE_SECRET_KEY", "t" * 64)

from Backend.config import CONFIG  # noqa: E402

_TEMP_DIR = tempfile.TemporaryDirectory(prefix="dividendlife_test_")

CONFIG["database_path"] = str(Path(_TEMP_DIR.name) / "test.db")
CONFIG["external_data_updates_enabled"] = True
CONFIG["stock_metadata"] = {
    "1": {"ticker": "TSTA", "currency": "EUR", "detail_url": "x"},
    "2": {"ticker": "TSTB", "currency": "EUR", "detail_url": "x"},
}

from fastapi.testclient import TestClient  # noqa: E402

from Backend.database import SessionLocal, init_db  # noqa: E402
from Backend.main import app  # noqa: E402
from Backend.models.stock import Stock  # noqa: E402
from Backend.services.stock_service import StockService  # noqa: E402

PRICES: dict[str, Decimal | Exception] = {}


def _fake_fetch(self: StockService, ticker: str) -> Decimal:
    """Liefert den simulierten Kurs eines Tickers.

    Args:
        ticker (str): Aktienkürzel.

    Returns:
        Decimal: Simulierter Kurs.

    Raises:
        ValueError: Wenn für den Ticker ein Fehler simuliert wird.

    Test:
        - Ein hinterlegter Kurs wird zurückgegeben.
        - Ein hinterlegter Fehler wird ausgelöst.
    """
    value = PRICES[ticker]

    if isinstance(value, Exception):
        raise value

    return value


def seed_stocks() -> dict[str, int]:
    """Legt zwei fiktive Testaktien an.

    Returns:
        dict[str, int]: Zuordnung Ticker zu Aktien-ID.

    Test:
        - Es werden genau zwei Aktien angelegt.
        - Die Kurse sind zunächst nicht aktuell.
    """
    init_db()

    with SessionLocal() as db:
        stocks = [
            Stock(company_name="Test Alpha AG", ticker="TSTA"),
            Stock(company_name="Test Beta AG", ticker="TSTB"),
        ]
        db.add_all(stocks)
        db.commit()
        return {s.ticker: s.stock_id for s in stocks}


@contextmanager
def client_with_mock():
    """Stellt den TestClient mit simuliertem Kursabruf bereit.

    Yields:
        TestClient: Client der Backend-Anwendung.

    Test:
        - Der externe Abruf wird durch PRICES ersetzt.
        - Der Scheduler startet nicht mit externen Abrufen.
    """
    with patch.object(StockService, "_fetch_stock_price", _fake_fetch):
        with patch(
            "Backend.tasks.scheduler.Scheduler.start", lambda self: None
        ):
            with TestClient(app) as client:
                yield client


def register(client: TestClient, username: str) -> dict:
    """Registriert einen Testbenutzer.

    Args:
        client (TestClient): Backend-Client.
        username (str): Benutzername.

    Returns:
        dict: Header mit Bearer-Token.

    Test:
        - Eine gültige Registrierung liefert einen Token.
        - Ein doppelter Benutzername wird abgelehnt.
    """
    response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test Person",
            "birth_date": "1990-01-01",
            "username": username,
            "password": "Passwort1!",
            "password_confirmation": "Passwort1!",
        },
    )
    response.raise_for_status()
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


# End of module
