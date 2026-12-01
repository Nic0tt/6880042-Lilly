# Gesamtarchitektur (Three-Tier)

<!-- date: 2026-11-27 -->

Der Browser kommuniziert ausschließlich mit dem Frontend. Das Frontend leitet
Datenanfragen über den `APIClient` an das Backend weiter. Nur das Backend
greift auf die Datenbank und die externe Quelle TraderFox zu.

```mermaid
flowchart LR
    subgraph Praesentation["Präsentationsschicht (Port 8001)"]
        B[Browser<br/>HTML, CSS, JavaScript, Chart.js]
        F[Frontend/main.py<br/>FastAPI + Jinja2]
        AC[Frontend/api_client.py<br/>APIClient]
    end
    subgraph Anwendung["Anwendungsschicht (Port 8000)"]
        API[Backend/api/*<br/>REST /api/v1]
        SV[Backend/services/*<br/>Geschäftslogik]
        SC[Backend/tasks/scheduler.py<br/>APScheduler]
    end
    subgraph Daten["Datenschicht"]
        DB[(SQLite<br/>dividendlife.db)]
    end
    TF[(TraderFox<br/>externe Quelle)]

    B -->|HTML-Seiten und /data/*| F
    F --> AC
    AC -->|HTTP + Bearer-JWT| API
    API --> SV
    SV -->|SQLAlchemy| DB
    SC --> SV
    SV -->|Requests + BeautifulSoup| TF
```

Das Frontend greift nie direkt auf Datenbank, Backend-Services oder TraderFox zu.
