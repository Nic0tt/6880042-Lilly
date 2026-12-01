# Ablaufdiagramm: Dividendenaktualisierung

<!-- date: 2026-11-27 -->

TraderFox liefert je Geschäftsjahr nur eine Dividendenrendite in Prozent.
DividendLife berechnet daraus eine **Näherung**: Dividende je Aktie =
Rendite × aktueller Kurs. Der Ausschüttungsrhythmus ist nicht verfügbar.

```mermaid
flowchart TD
    A[Start: täglich 18:00 oder Backend-Start] --> B{externe Abrufe aktiviert?}
    B -- nein --> Z[Ende ohne Änderung]
    B -- ja --> C[nächste Aktie mit bekanntem Kurs]
    C --> D[Detailseite von TraderFox abrufen]
    D --> E{Abruf und Tabelle table-pd ok?}
    E -- nein --> F[Fehler protokollieren,<br/>alter Wert bleibt]
    E -- ja --> G[neueste bekannte Rendite lesen<br/>'-' wird übersprungen]
    G --> H{Rendite vorhanden?}
    H -- nein --> F
    H -- ja --> I{0 ≤ Rendite ≤ 15 %?}
    I -- nein --> J[als unplausibel verwerfen,<br/>alter Wert bleibt]
    I -- ja --> K[annual_dividend = Kurs × Rendite / 100<br/>dividend_updated = jetzt UTC]
    F --> L{weitere Aktie?}
    J --> L
    K --> L
    L -- ja --> C
    L -- nein --> M[Commit der Transaktion]
    M --> Z
```
