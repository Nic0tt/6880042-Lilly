# Sequenzdiagramm: Aktienverkauf einer Kaufposition

<!-- date: 2026-11-27 -->

```mermaid
sequenceDiagram
    actor U as Benutzer
    participant P as portfolio.js
    participant T as trade.js
    participant B as Backend /api/v1

    U->>P: Unternehmen aufklappen
    P-->>U: Kaufpositionen mit Button "Verkaufen"
    U->>T: /portfolio/{position_id}/sell
    T->>B: GET /portfolio/sell/{position_id}
    alt Position gehört anderem Benutzer
        B-->>T: 404 POSITION_NOT_FOUND
    else eigene Position
        B-->>T: Aktie, Position, max_sellable_quantity
    end
    U->>T: Anzahl eingeben (Teil- oder Komplettverkauf)
    T->>B: POST /portfolio/sell (position_id, quantity, confirmed_price)
    alt Kursänderung
        B-->>T: 409 PRICE_CHANGED, erneute Bestätigung
    else Bestand zu klein
        B-->>T: 409 INSUFFICIENT_QUANTITY
    else erfolgreich
        B-->>T: 201 mit realized_profit_loss und Prozent
    end
```
