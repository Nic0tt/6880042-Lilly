"""Modulbeschreibung

    Einmalige Prüfung der externen Datenbeschaffung und der
    Scheduler-Dividendenaktualisierung mit simulierten
    TraderFox-Seiten (ohne Netzwerkzugriff).
    Aufruf: python tests_manual/run_external_tests.py

    author: Lilly Dürr
    date: 2026-11-27
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung: Implementierungsvorschlag
# Siehe KI-Log: KI-061.

import sys
import warnings
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import trade_env as env  # noqa: E402
from Backend.config import CONFIG  # noqa: E402
from Backend.database import SessionLocal  # noqa: E402
from Backend.models.stock import Stock  # noqa: E402
from Backend.services.stock_service import StockService  # noqa: E402
from Backend.tasks.scheduler import Scheduler  # noqa: E402

FAILED = 0


def page(rows: list[tuple[str, str]]) -> str:
    """Erzeugt eine simulierte TraderFox-Detailseite.

    Args:
        rows (list[tuple[str, str]]): Jahr und Dividendenzelle.

    Returns:
        str: HTML mit der Tabelle table-pd.

    Test:
        - Jede Zeile erscheint als Tabellenzeile.
        - Die Spalte Dividende ist die sechste Spalte.
    """
    body = "".join(
        f"<tr><td>{y}</td><td>1</td><td>1</td><td>1</td><td>1</td>"
        f"<td>{d}</td><td>1</td><td>1</td></tr>"
        for y, d in rows
    )
    return (
        '<table id="table-pd"><thead><tr><th>Datum</th><th>Umsatz</th>'
        "<th>EBIT</th><th>Gewinn</th><th>EPS</th><th>Dividende</th>"
        "<th>KGV</th><th>KUV</th></tr></thead><tbody>"
        f"{body}</tbody></table>"
    )


def check(name: str, condition: bool, detail: str = "") -> None:
    """Gibt das Ergebnis einer Prüfung aus.

    Args:
        name (str): Bezeichnung.
        condition (bool): Ergebnis.
        detail (str): Zusatzinformation.

    Test:
        - Erfüllte Bedingung ergibt OK.
        - Verletzte Bedingung ergibt FEHLER und zählt.
    """
    global FAILED
    FAILED += 0 if condition else 1
    print(f"[{'OK' if condition else 'FEHLER'}] {name} "
          f"{'' if condition else detail}")


def main() -> int:
    """Führt alle Prüfungen aus.

    Returns:
        int: 0 bei Erfolg, sonst 1.

    Test:
        - Alle Prüfungen sind bei korrekter Implementierung OK.
        - Ein Fehler ergibt Exit-Code 1.
    """
    env.seed_stocks()
    CONFIG["stock_metadata"] = {
        "1": {"ticker": "TSTA", "currency": "EUR", "detail_url": "a"},
        "2": {"ticker": "TSTB", "currency": "EUR", "detail_url": "b"},
    }
    with SessionLocal() as db:
        for ticker, price in (("TSTA", "100.00"), ("TSTB", "50.00")):
            stock = db.query(Stock).filter_by(ticker=ticker).one()
            stock.current_price = Decimal(price)
        db.commit()

    svc = StockService(SessionLocal())

    check("X01 Rendite 1,62% -> 1.62",
          svc._parse_dividend_yield(page([("2025", "1,62%")]))
          == Decimal("1.62"))
    check("X02 Neuestes Jahr '-' -> naechstaelteres Jahr",
          svc._parse_dividend_yield(page([("2025", "-"), ("2024", "3,5%")]))
          == Decimal("3.5"))
    check("X03 Nur '-' -> None (unbekannt, nicht 0)",
          svc._parse_dividend_yield(page([("2025", "-")])) is None)
    try:
        svc._parse_dividend_yield("<html></html>")
        check("X04 Seite ohne Tabelle -> ValueError", False)
    except ValueError:
        check("X04 Seite ohne Tabelle -> ValueError", True)

    pages = {
        "a": page([("2025", "2,00%")]),
        "b": page([("2025", "28,53%")]),
    }

    class Resp:
        """Simulierte HTTP-Antwort mit festem Text."""

        def __init__(self, text: str) -> None:
            """Speichert den simulierten Antworttext.

            Args:
                text (str): HTML der Antwort.

            Test:
                - Der Text ist über .text lesbar.
                - Ein leerer Text wird akzeptiert.
            """
            self.text = text

        def raise_for_status(self) -> None:
            """Simuliert eine erfolgreiche Antwort ohne Fehler.

            Test:
                - Der Aufruf löst keine Ausnahme aus.
                - Der Rückgabewert ist None.
            """
            return None

    def fake_get(url: str, timeout=None) -> Resp:
        """Liefert die simulierte Seite zur URL.

        Args:
            url (str): Detailseiten-URL aus der Konfiguration.
            timeout: Wird ignoriert.

        Returns:
            Resp: Simulierte Antwort.

        Test:
            - Eine bekannte URL liefert die hinterlegte Seite.
            - Eine unbekannte URL löst KeyError aus.
        """
        return Resp(pages[url])

    CONFIG["external_data_updates_enabled"] = True
    sched = Scheduler(SessionLocal)
    with patch("Backend.services.stock_service.requests.get", fake_get):
        sched._update_dividend_data()

    with SessionLocal() as db:
        a = db.query(Stock).filter_by(ticker="TSTA").one()
        b = db.query(Stock).filter_by(ticker="TSTB").one()
        check("X05 2 % bei 100 EUR -> 2.00 EUR Dividende",
              a.annual_dividend == Decimal("2.00"), str(a.annual_dividend))
        check("X06 Dividendenzeitpunkt gesetzt",
              a.dividend_updated is not None)
        check("X07 Rhythmus bleibt unbekannt (None)",
              a.dividend_frequency is None)
        check("X08 Unplausible Rendite 28,53 % nicht gespeichert",
              b.annual_dividend is None, str(b.annual_dividend))

    pages["a"] = page([("2025", "-")])
    with patch("Backend.services.stock_service.requests.get", fake_get):
        sched._update_dividend_data()
    with SessionLocal() as db:
        a = db.query(Stock).filter_by(ticker="TSTA").one()
        check("X09 Keine neue Rendite: alter Wert bleibt erhalten",
              a.annual_dividend == Decimal("2.00"))

    def failing_get(url: str, timeout=None):
        """Simuliert einen Netzwerkfehler.

        Args:
            url (str): Wird ignoriert.
            timeout: Wird ignoriert.

        Raises:
            requests.ConnectionError: Immer.

        Test:
            - Jeder Aufruf löst ConnectionError aus.
            - Der Fehler wird vom StockService abgefangen.
        """
        import requests
        raise requests.ConnectionError("simuliert")

    with patch("Backend.services.stock_service.requests.get", failing_get):
        sched._update_dividend_data()
    with SessionLocal() as db:
        a = db.query(Stock).filter_by(ticker="TSTA").one()
        check("X10 Netzwerkfehler: alter Wert bleibt, kein Absturz",
              a.annual_dividend == Decimal("2.00"))

    CONFIG["external_data_updates_enabled"] = False
    sched2 = Scheduler(SessionLocal)
    calls = []
    with patch.object(StockService, "update_dividend_data",
                      lambda self: calls.append(1)):
        sched2._update_dividend_data()
    check("X11 Abrufe deaktiviert: StockService wird nicht aufgerufen",
          calls == [])

    # --- Aktie ohne Stammdaten (z. B. fiktive Testaktie)
    CONFIG["external_data_updates_enabled"] = True
    with SessionLocal() as db:
        db.add(Stock(company_name="Ohne Stammdaten AG", ticker="NOMETA",
                     current_price=Decimal("10.00")))
        db.commit()
    requested: list[str] = []

    def recording_get(url: str, timeout=None) -> Resp:
        """Protokolliert abgerufene URLs.

        Args:
            url (str): Abgerufene Adresse.
            timeout: Wird ignoriert.

        Returns:
            Resp: Simulierte Antwort ohne Dividende.

        Test:
            - Jede abgerufene URL wird gespeichert.
            - Die Antwort enthält keine bekannte Rendite.
        """
        requested.append(url)
        return Resp(page([("2025", "-")]))

    with patch("Backend.services.stock_service.requests.get",
               recording_get), \
            patch("Backend.services.stock_service.logger") as log:
        StockService(SessionLocal()).update_dividend_data()
    check("X12 Aktie ohne Stammdaten: kein Abruf, kein Fehler im Log",
          "NOMETA" not in str(requested) and not log.exception.called,
          f"{requested} {log.exception.called}")

    # --- Erstladen ausserhalb der Handelszeit
    from datetime import datetime, timezone

    sched3 = Scheduler(SessionLocal)
    saturday = datetime(2026, 11, 28, 12, 0, tzinfo=timezone.utc)
    check("X13 Samstag ist keine Handelszeit",
          sched3._is_trading_time(saturday) is False)
    calls: list[str] = []
    with patch.object(StockService, "update_stock_data",
                      lambda self: calls.append("kurs")):
        with patch("Backend.tasks.scheduler.datetime") as clock:
            clock.now.return_value = saturday
            sched3._update_stock_data()
            check("X14 Ohne force ausserhalb der Handelszeit: kein Abruf",
                  calls == [])
            sched3._update_stock_data(force=True)
            check("X15 Mit force ausserhalb der Handelszeit: ein Abruf",
                  calls == ["kurs"], str(calls))

    order: list[str] = []
    sched4 = Scheduler(SessionLocal)
    with patch.object(Scheduler, "_cleanup_expired_sessions",
                      lambda self: order.append("cleanup")), \
            patch.object(Scheduler, "_update_stock_data",
                         lambda self, force=False: order.append(
                             f"kurse(force={force})")), \
            patch.object(Scheduler, "_catch_up_missed_jobs",
                         lambda self: order.append("nachholen")), \
            patch.object(Scheduler, "_update_dividend_data",
                         lambda self: order.append("dividenden")), \
            patch.object(Scheduler, "_register_jobs",
                         lambda self: order.append("register")), \
            patch.object(Scheduler, "_is_trading_time",
                         lambda self, now: False), \
            patch.object(sched4.scheduler, "start", lambda: None):
        sched4.start()
    check("X16 Start ausserhalb der Handelszeit: Erstladen erst nach dem "
          "Nachholen",
          order == ["cleanup", "kurse(force=False)", "nachholen",
                    "kurse(force=True)", "dividenden", "register"],
          str(order))

    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())

# End of module
