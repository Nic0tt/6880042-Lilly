# Ablaufdiagramm: Start und Beenden (`python main.py`)

<!-- date: 2026-11-27 -->

```mermaid
flowchart TD
    A[python main.py] --> B[config.json lesen: Ports prüfen]
    B --> C{Ports 8000 und 8001 frei?}
    C -- nein --> X[Meldung ausgeben, nichts starten,<br/>fremde Prozesse nie beenden]
    C -- ja --> D{Schlüssel in Umgebung gültig?}
    D -- ja --> E[Schlüssel übernehmen]
    D -- nein --> E2[zufälligen Schlüssel erzeugen,<br/>nur an Kindprozesse vererben]
    E --> F[Backend-Prozess starten]
    E2 --> F
    F --> G{/health antwortet innerhalb 60 s?}
    G -- nein --> Y[Fehler, alle eigenen Prozesse beenden]
    G -- ja --> H[Frontend-Prozess starten]
    H --> I[optional Browser öffnen]
    I --> J{Strg+C, SIGTERM oder Prozess endet?}
    J -- ja --> K[Frontend beenden, dann Backend beenden]
    K --> L[Ende ohne verwaiste Prozesse]
```
