"""Modulbeschreibung

    Einmalige automatisierte Prüfung des Aktienhandels
    (Backend-Verträge, die das Frontend nutzt) gegen eine
    temporäre Testdatenbank mit simulierten Kursen.
    Aufruf: python tests_manual/run_trade_tests.py

    author: Lilly Dürr
    date: 2026-11-27
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung: Implementierungsvorschlag
# Siehe KI-Log: KI-056.

import sys
import warnings
from decimal import Decimal
from pathlib import Path

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import trade_env as env  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    """Protokolliert das Ergebnis einer Prüfung.

    Args:
        name (str): Bezeichnung der Prüfung.
        condition (bool): Ergebnis der Prüfung.
        detail (str): Zusatzinformation bei Fehlern.

    Test:
        - Eine erfüllte Bedingung wird als OK ausgegeben.
        - Eine verletzte Bedingung wird als FEHLER ausgegeben.
    """
    RESULTS.append((name, condition, detail))
    print(f"[{'OK' if condition else 'FEHLER'}] {name}"
          f"{'' if condition else ' -> ' + detail}")


def main() -> int:
    """Führt alle Handelstests aus.

    Returns:
        int: 0 bei Erfolg, sonst 1.

    Test:
        - Bei korrekter Backend-Implementierung
          sind alle Prüfungen erfüllt.
        - Ein einziger Fehler ergibt Exit-Code 1.
    """
    ids = env.seed_stocks()
    a, b = ids["TSTA"], ids["TSTB"]
    env.PRICES.update(
        {"TSTA": Decimal("100.00"), "TSTB": Decimal("320.00")}
    )
    base = "/api/v1/portfolio"

    with env.client_with_mock() as c:
        h = env.register(c, "alice")
        h2 = env.register(c, "bob")

        r = c.get(f"{base}/buy/{a}", headers=h)
        check("T01 Kaufinfo: Kurs noch nicht aktuell -> max 0",
              r.status_code == 200 and r.json()["max_buyable_quantity"] == 0,
              r.text)

        r = c.post(f"{base}/buy", headers=h, json={
            "stock_id": a, "quantity": 5, "confirmed_price": "100.00"})
        check("T02 Kauf 5 x 100 EUR -> 201, Gesamt 500.00",
              r.status_code == 201 and r.json()["total_amount"] == "500.00",
              r.text)
        pos = r.json()["position_id"]

        r = c.get(f"{base}/buy/{a}", headers=h)
        check("T03 Guthaben nach Kauf 12500.00, max 125",
              r.json()["cash_balance"] == "12500.00"
              and r.json()["max_buyable_quantity"] == 125, r.text)

        r = c.post(f"{base}/buy", headers=h, json={
            "stock_id": a, "quantity": 1, "confirmed_price": "99.00"})
        d = r.json()
        check("T04 PRICE_CHANGED -> 409 mit Details",
              r.status_code == 409 and d["error_code"] == "PRICE_CHANGED"
              and d["details"]["current_price"] == "100.00"
              and d["details"]["new_total_amount"] == "100.00", r.text)

        r = c.get(base, headers=h)
        check("T05 Nach PRICE_CHANGED keine Teilbuchung (Bestand 5)",
              r.json()["stocks"][0]["total_quantity"] == 5, r.text)

        r = c.post(f"{base}/buy", headers=h, json={
            "stock_id": a, "quantity": 126, "confirmed_price": "100.00"})
        check("T06 Zu wenig Guthaben -> INSUFFICIENT_BALANCE",
              r.status_code == 409
              and r.json()["error_code"] == "INSUFFICIENT_BALANCE", r.text)

        for bad in (0, -1, 1.5, "3"):
            r = c.post(f"{base}/buy", headers=h, json={
                "stock_id": a, "quantity": bad,
                "confirmed_price": "100.00"})
            check(f"T07 Ungueltige Anzahl {bad!r} -> 400/422",
                  r.status_code in (400, 422), r.text)

        r = c.post(f"{base}/buy", headers=h, json={
            "stock_id": a, "quantity": 1, "confirmed_price": "100.00",
            "user_id": 2})
        check("T08 Fremde user_id im Request wird abgelehnt",
              r.status_code in (400, 422), r.text)

        env.PRICES["TSTB"] = ValueError("simuliert")
        r = c.post(f"{base}/buy", headers=h, json={
            "stock_id": b, "quantity": 1, "confirmed_price": "320.00"})
        check("T09 Kursabruf schlaegt fehl -> 503 STOCK_DATA_UNAVAILABLE",
              r.status_code == 503
              and r.json()["error_code"] == "STOCK_DATA_UNAVAILABLE", r.text)
        env.PRICES["TSTB"] = Decimal("320.00")

        r = c.post(f"{base}/buy", headers=h, json={
            "stock_id": 9999, "quantity": 1, "confirmed_price": "1.00"})
        check("T10 Unbekannte Aktie -> 404 STOCK_NOT_FOUND",
              r.status_code == 404
              and r.json()["error_code"] == "STOCK_NOT_FOUND", r.text)

        r = c.get(f"{base}/sell/{pos}", headers=h)
        check("T11 Verkaufsinfo: max 5, Position vollstaendig",
              r.status_code == 200 and r.json()["max_sellable_quantity"] == 5
              and r.json()["position"]["original_quantity"] == 5, r.text)

        r = c.get(f"{base}/sell/{pos}", headers=h2)
        check("T12 Fremde Position (Info) -> 404",
              r.status_code == 404, r.text)

        r = c.post(f"{base}/sell", headers=h2, json={
            "position_id": pos, "quantity": 1, "confirmed_price": "100.00"})
        check("T13 Fremde Position (Verkauf) -> 404 POSITION_NOT_FOUND",
              r.status_code == 404
              and r.json()["error_code"] == "POSITION_NOT_FOUND", r.text)

        env.PRICES["TSTA"] = Decimal("130.00")
        r = c.post(f"{base}/sell", headers=h, json={
            "position_id": pos, "quantity": 3, "confirmed_price": "100.00"})
        d = r.json()
        check("T14 Verkauf mit altem Kurs -> PRICE_CHANGED 130.00 / 390.00",
              r.status_code == 409 and d["error_code"] == "PRICE_CHANGED"
              and d["details"]["current_price"] == "130.00"
              and d["details"]["new_total_amount"] == "390.00", r.text)

        r = c.post(f"{base}/sell", headers=h, json={
            "position_id": pos, "quantity": 3, "confirmed_price": "130.00"})
        d = r.json()
        check("T15 Teilverkauf 3 x 130: Erloes 390, Gewinn 90 (30 %)",
              r.status_code == 201 and d["total_amount"] == "390.00"
              and Decimal(d["realized_profit_loss"]) == Decimal("90")
              and Decimal(d["realized_profit_loss_percentage"])
              == Decimal("30"), r.text)

        r = c.get(f"{base}/sell/{pos}", headers=h)
        p = r.json()["position"]
        check("T16 Rest: 2 Aktien, Einkaufswert 200, Wert 260",
              r.json()["max_sellable_quantity"] == 2
              and p["remaining_quantity"] == 2
              and Decimal(p["remaining_cost"]) == Decimal("200")
              and Decimal(p["current_value"]) == Decimal("260"), r.text)

        r = c.post(f"{base}/sell", headers=h, json={
            "position_id": pos, "quantity": 3, "confirmed_price": "130.00"})
        check("T17 Verkauf ueber Bestand -> INSUFFICIENT_QUANTITY",
              r.status_code == 409
              and r.json()["error_code"] == "INSUFFICIENT_QUANTITY", r.text)

        r = c.post(f"{base}/sell", headers=h, json={
            "position_id": pos, "quantity": 2, "confirmed_price": "130.00"})
        check("T18 Vollverkauf 2 x 130 -> 201", r.status_code == 201, r.text)

        r = c.get(base, headers=h)
        check("T19 Verkaufte Position nicht mehr im Portfolio",
              r.json()["stocks"] == [], r.text)

        r = c.get(f"{base}/buy/{a}", headers=h)
        check("T20 Guthaben: 13000-500+390+260 = 13150.00",
              r.json()["cash_balance"] == "13150.00", r.text)

        r = c.get(f"{base}/transactions", headers=h)
        t = r.json()
        check("T21 Historie: 3 Eintraege, neueste zuerst, Kauf ohne Gewinn",
              len(t) == 3 and t[0]["transaction_type"] == "SELL"
              and t[-1]["transaction_type"] == "BUY"
              and t[-1]["realized_profit_loss"] is None, r.text)

        r = c.get(f"{base}/transactions", headers=h2)
        check("T22 Zweiter Benutzer sieht keine fremden Transaktionen",
              r.json() == [], r.text)

        r = c.get(f"{base}/buy/{a}")
        check("T23 Ohne Token -> 401", r.status_code == 401, r.text)

        r = c.post(f"{base}/buy", headers=h2, json={
            "stock_id": b, "quantity": 40, "confirmed_price": "320.00"})
        check("T24 Zweiter Benutzer: 40 x 320 = 12800 -> 201",
              r.status_code == 201, r.text)
        r = c.post(f"{base}/buy", headers=h2, json={
            "stock_id": b, "quantity": 1, "confirmed_price": "320.00"})
        check("T25 Danach Rest 200 EUR -> INSUFFICIENT_BALANCE",
              r.status_code == 409
              and r.json()["error_code"] == "INSUFFICIENT_BALANCE", r.text)

    # --- Dashboard-Kennzahlen (Aufgabenstellung 5.2)
    env.PRICES["TSTA"] = Decimal("100.00")
    with env.client_with_mock() as c:
        h = env.register(c, "carol")
        h2 = env.register(c, "dave")
        d = c.get("/api/v1/dashboard", headers=h).json()
        check("D01 Leeres Konto: investiert 0, realisiert 0",
              d["invested_capital"] == "0.00"
              and d["realized_profit_loss"] == "0.00", str(d))
        r = c.post(f"{base}/buy", headers=h, json={
            "stock_id": a, "quantity": 5, "confirmed_price": "100.00"})
        pos = r.json()["position_id"]
        d = c.get("/api/v1/dashboard", headers=h).json()
        check("D02 Nach Kauf 5 x 100: investiertes Kapital 500.00",
              d["invested_capital"] == "500.00", str(d))
        env.PRICES["TSTA"] = Decimal("130.00")
        c.post(f"{base}/sell", headers=h, json={
            "position_id": pos, "quantity": 3, "confirmed_price": "130.00"})
        d = c.get("/api/v1/dashboard", headers=h).json()
        check("D03 Verkauf 3 x 130: realisiert 90.00, investiert 200.00",
              d["realized_profit_loss"] == "90.00"
              and d["invested_capital"] == "200.00", str(d))
        r = c.post(f"{base}/buy", headers=h, json={
            "stock_id": a, "quantity": 1, "confirmed_price": "130.00"})
        env.PRICES["TSTA"] = Decimal("100.00")
        c.post(f"{base}/sell", headers=h, json={
            "position_id": r.json()["position_id"], "quantity": 1,
            "confirmed_price": "100.00"})
        d = c.get("/api/v1/dashboard", headers=h).json()
        check("D04 Gewinn 90 und Verlust 30: Summe 60.00",
              d["realized_profit_loss"] == "60.00", str(d))
        d2 = c.get("/api/v1/dashboard", headers=h2).json()
        check("D05 Fremder Benutzer sieht 0.00 / 0.00",
              d2["invested_capital"] == "0.00"
              and d2["realized_profit_loss"] == "0.00", str(d2))
        # TSTA besitzt hier keine Dividende (annual_dividend ist NULL);
        # der Benutzer hält noch Aktien dieser Position.
        check("D06 Unbekannte Dividende: monatlich None (nicht 0)",
              d["monthly_net_dividends"] is None, str(d))
        from Backend.database import SessionLocal
        from Backend.models.stock import Stock
        with SessionLocal() as db:
            stock = db.query(Stock).filter_by(ticker="TSTA").one()
            stock.annual_dividend = Decimal("6.00")
            db.commit()
        d = c.get("/api/v1/dashboard", headers=h).json()
        check("D07 Dividende 6 EUR x 2 Aktien x 0,7 / 12 = 0.7000",
              Decimal(d["monthly_net_dividends"]) == Decimal("0.70"),
              str(d))

    failed = [r for r in RESULTS if not r[1]]
    print(f"\n{len(RESULTS) - len(failed)} von {len(RESULTS)} Pruefungen "
          "erfolgreich.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

# End of module
