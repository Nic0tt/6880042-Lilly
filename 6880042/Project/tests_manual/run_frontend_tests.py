"""Modulbeschreibung

    Einmalige Prüfung der Frontend-Seiten und der
    Datenrouten-Whitelist mit dem FastAPI-TestClient.
    Aufruf: python tests_manual/run_frontend_tests.py

    author: Lilly Dürr
    date: 2026-11-27
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung: Implementierungsvorschlag
# Siehe KI-Log: KI-056.

import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

from fastapi.testclient import TestClient  # noqa: E402

from Frontend.main import app  # noqa: E402

PAGES = {
    "/stocks/1/buy": ("trade-root", 'data-trade-mode="buy"'),
    "/portfolio/1/sell": ("trade-root", 'data-trade-mode="sell"'),
}

ALL_OK = True


def check(name: str, condition: bool) -> None:
    """Gibt das Ergebnis einer Prüfung aus.

    Args:
        name (str): Bezeichnung.
        condition (bool): Ergebnis.

    Test:
        - Erfüllte Bedingung ergibt OK.
        - Verletzte Bedingung ergibt FEHLER.
    """
    global ALL_OK
    ALL_OK = ALL_OK and condition
    print(f"[{'OK' if condition else 'FEHLER'}] {name}")


def main() -> int:
    """Führt die Frontend-Prüfungen aus.

    Returns:
        int: 0 bei Erfolg, sonst 1.

    Test:
        - Alle Seiten liefern HTTP 200 mit Inhalt.
        - Ungültige IDs liefern HTTP 422.
    """
    client = TestClient(app)

    for path, markers in PAGES.items():
        r = client.get(path)
        check(f"F01 {path} -> 200", r.status_code == 200)
        check(
            f"F02 {path} enthaelt Handelsformular",
            all(m in r.text for m in markers)
            and "Diese Seite befindet sich in Entwicklung" not in r.text
            and "js/trade.js" in r.text,
        )

    for path in ("/stocks/0/buy", "/stocks/-1/buy", "/portfolio/abc/sell"):
        check(f"F03 {path} -> 422",
              client.get(path).status_code == 422)

    r = client.get("/data/portfolio/buy/1")
    check("F04 Datenroute ohne Token -> 401", r.status_code == 401)

    r = client.get("/data/portfolio/buy/abc",
                   headers={"Authorization": "Bearer x"})
    check("F05 Ungueltige ID in Datenroute -> 404", r.status_code == 404)

    return 0 if ALL_OK else 1


if __name__ == "__main__":
    sys.exit(main())

# End of module
