"""Modulbeschreibung

    Startet Backend (8000) und Frontend (8001) mit temporärer
    Testdatenbank und simulierten Kursen für den Browsertest
    e2e_browser.js. Der Kurs einer Aktie lässt sich zur Laufzeit
    ändern, indem die Datei /tmp/set_price mit "TICKER PREIS"
    geschrieben wird; der neue Kurs steht danach sofort in der
    Datenbank. Die Produktivdatenbank bleibt unberührt.

    Aufruf: python tests_manual/e2e/e2e_server.py [--no-refresh]

    author: Lilly Dürr
    date: 2026-11-27
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung: Implementierungsvorschlag
# Siehe KI-Log: KI-056.

import sys
import threading
import time
import warnings
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import trade_env as env  # noqa: E402
import uvicorn  # noqa: E402

from Backend.database import SessionLocal  # noqa: E402
from Backend.models.stock import Stock  # noqa: E402
from Backend.services.stock_service import StockService  # noqa: E402

SIGNAL_FILE = Path("/tmp/set_price")


def serve(app, port: int) -> None:
    """Startet eine uvicorn-Anwendung in einem Hintergrund-Thread.

    Args:
        app: ASGI-Anwendung oder Importpfad.
        port (int): Port auf 127.0.0.1.

    Test:
        - Die Anwendung ist nach kurzer Zeit erreichbar.
        - Der Thread endet mit dem Hauptprogramm.
    """
    server = uvicorn.Server(
        uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    )
    threading.Thread(target=server.run, daemon=True).start()


def refresh_prices() -> None:
    """Markiert die simulierten Kurse als aktuell.

    Im Testbetrieb läuft der Scheduler nicht. Ohne diese Aktualisierung
    würde die Kauf- und Verkaufsseite jeden Kurs als nicht aktuell
    sperren. Jede Aktie wird in einer eigenen kurzen Sitzung
    aktualisiert; Fehler einer Aktie werden ignoriert.

    Test:
        - Nach dem Aufruf gilt der Kurs der Testaktien als aktuell.
        - Ein simulierter Abruffehler verändert die anderen Aktien nicht.
        - Die Datenbank bleibt zwischen den Aktien nicht gesperrt.
    """
    with SessionLocal() as db:
        stock_ids = [stock.stock_id for stock in db.query(Stock).all()]

    for stock_id in stock_ids:
        # Eine eigene, kurze Sitzung je Aktie: SQLite erlaubt nur einen
        # Schreiber, eine lange Sitzung würde Anfragen der Seiten blockieren.
        with SessionLocal() as db:
            try:
                StockService(db).refresh_stock_price(stock_id)
                db.commit()
            except ValueError:
                db.rollback()


def main(refresh_enabled: bool = True) -> None:
    """Richtet die Testumgebung ein und überwacht die Signaldatei.

    Args:
        refresh_enabled (bool): Erneuert die simulierten Kurse alle
            45 Sekunden. Der Browsertest deaktiviert das.

    Test:
        - Mit refresh_enabled=False wird nach dem Start nicht mehr
          erneuert, der Kurs gilt nach 60 Sekunden als nicht aktuell.
        - Mit refresh_enabled=True bleiben die Kurse aktuell.
        - Beide Server starten mit den simulierten Kursen.
        - Eine Signaldatei ändert den simulierten Kurs.
    """
    ids = env.seed_stocks()
    env.PRICES.update({"TSTA": Decimal("100.00"), "TSTB": Decimal("320.00")})

    with patch.object(StockService, "_fetch_stock_price", env._fake_fetch), \
            patch("Backend.tasks.scheduler.Scheduler.start", lambda s: None):
        serve("Backend.main:app", 8000)

        from Frontend.main import app as frontend_app

        serve(frontend_app, 8001)

        refresh_prices()

        print("READY", ids, flush=True)

        # Die simulierten Kurse ändern sich nicht von selbst. Damit sie
        # "aktuell" bleiben (max_price_age = 60 s), werden sie standardmäßig
        # alle 45 Sekunden erneuert. Der automatische Browsertest startet den
        # Server mit --no-refresh: Trifft eine Erneuerung zeitgleich auf einen
        # Schreibzugriff einer Seite, kann SQLite "database is locked" melden
        # (Testdokument, Kapitel 9, Punkt 13).
        for tick in range(6000):
            if refresh_enabled and tick % 150 == 0:
                refresh_prices()

            if SIGNAL_FILE.exists():
                ticker, value = SIGNAL_FILE.read_text().split()
                SIGNAL_FILE.unlink()
                env.PRICES[ticker] = Decimal(value)
                refresh_prices()
                print("PRICE", ticker, value, flush=True)
            time.sleep(0.3)


if __name__ == "__main__":
    main(refresh_enabled="--no-refresh" not in sys.argv[1:])

# End of module
