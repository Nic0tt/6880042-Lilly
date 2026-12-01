# Sequenzdiagramm: Aktienkauf mit Kursänderung

<!-- date: 2026-11-27 -->

Der Kauf wird nie automatisch zu einem geänderten Kurs ausgeführt. Bei
`PRICE_CHANGED` ist noch nichts gebucht; der Benutzer bestätigt den neuen
Kurs erneut.

```mermaid
sequenceDiagram
    actor U as Benutzer
    participant T as trade.js
    participant F as Frontend /data
    participant B as Backend /api/v1
    participant X as TraderFox

    U->>T: Seite /stocks/{id}/buy öffnen
    T->>F: GET /data/portfolio/buy/{id}
    F->>B: GET /portfolio/buy/{id}
    B-->>T: Aktie, Guthaben, max. Anzahl
    U->>T: Anzahl eingeben, "Kauf prüfen"
    T-->>U: Dialog mit Kurs und Gesamtbetrag
    U->>T: "Verbindlich kaufen" (genau ein Request)
    T->>F: POST /data/portfolio/buy (stock_id, quantity, confirmed_price)
    F->>B: POST /portfolio/buy
    B->>X: Kurs erneut abrufen
    X-->>B: aktueller Kurs
    alt Kurs weicht ab
        B-->>T: 409 PRICE_CHANGED (current_price, new_total_amount, max_quantity)
        T-->>U: neuer Kurs und Betrag, erneute Bestätigung nötig
    else Guthaben zu klein
        B-->>T: 409 INSUFFICIENT_BALANCE
    else Kurs nicht verfügbar
        B-->>T: 503 STOCK_DATA_UNAVAILABLE
    else Kurs stimmt
        B->>B: Guthaben abziehen, Position und Transaktion anlegen (eine DB-Transaktion)
        B-->>T: 201 TransactionResponse
        T-->>U: Kaufbestätigung, Button "Zum Portfolio"
    end
```
