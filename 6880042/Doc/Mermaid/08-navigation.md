# Navigationsdiagramm

<!-- date: 2026-11-27 -->

```mermaid
flowchart TD
    L[/login/] --> D[/dashboard/]
    R[/register/] --> D
    D --- S[/stocks/]
    D --- P[/portfolio/]
    D --- E[/settings/]
    S -->|Kaufen| BUY[/stocks/id/buy/]
    BUY -->|Zum Portfolio| P
    P --- DIV[/portfolio/dividends/]
    P --- TX[/portfolio/transactions/]
    P -->|Verkaufen je Position| SELL[/portfolio/position_id/sell/]
    SELL -->|Zum Portfolio| P
    E -->|Konto löschen| L
    D -->|Abmelden| L
```
