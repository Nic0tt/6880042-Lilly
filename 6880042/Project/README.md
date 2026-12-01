
# DividendLife

## 1. Projektbeschreibung

DividendLife ist eine webbasierte Anwendung zur Simulation von Aktieninvestitionen und Dividendeneinnahmen. Benutzer können mit einem virtuellen Startkapital von 13.000 Euro Aktien kaufen und verkaufen sowie die Entwicklung ihres Portfolios verfolgen.

Die Anwendung ermöglicht es, erwartete Dividendeneinnahmen
zu berechnen und diese den persönlichen monatlichen Ausgaben
gegenüberzustellen. Ziel ist es, den Umgang mit Aktien,
Dividenden und finanzieller Planung verständlich zu vermitteln.

## 2. Projektinformationen

Autorin: Lilly Dürr
Version: 1.0.0
Lizenz: All rights reserved
Programmiersprache: Python

## 3. Verwendete Technologien

### Backend

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- APScheduler
- Requests
- BeautifulSoup
- bcrypt
- python-jose

### Frontend

- FastAPI
- Jinja2
- HTML
- CSS
- JavaScript
- Chart.js

### Entwicklungswerkzeuge

- Visual Studio Code
- DBeaver
- Markdown
- Mermaid

## 4. Systemvoraussetzungen

- Python 3.14 (entwickelt und getestet mit 3.14.4; die Autorin verwendete 3.14.3)
- pip
- Webbrowser
- Internetverbindung für den Abruf aktueller Aktiendaten (nur bei `external_data_updates_enabled: true`)
- Optional für den Browsertest: Node.js (npm)

## 5. Installation

Aus dem Ordner `Project`:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Unter Linux/macOS: `source .venv/bin/activate`.

## 6. Konfiguration

Die zentralen Einstellungen befinden sich in `config.json`:

| Schlüssel | Bedeutung |
|---|---|
| `initial_capital` | virtuelles Startkapital (13.000 €) |
| `tax_rate` | pauschaler Steuerabzug auf Dividenden (0,30) |
| `token_expire_minutes` | Sitzungsdauer (60) |
| `update_interval` | Kursaktualisierung in Sekunden (20) |
| `external_data_updates_enabled` | `true` aktiviert Abrufe bei TraderFox (ausgeliefert: `true`); `false` schaltet alle externen Abrufe ab |
| `dividend_update_time` | tägliche Dividendenaktualisierung (18:00) |
| `stock_history_times`, `portfolio_history_time` | Speicherzeitpunkte der Historien |
| `session_cleanup_time` | Bereinigung abgelaufener Sitzungen (00:00) |
| `source_url`, `stock_metadata` | TraderFox-DAX-Übersicht und Zuordnung der 40 DAX-Aktien (ID → Kürzel, Währung, Detailseite) |
| `max_price_age` | maximales Alter eines Kurses für den Handel in Sekunden (60) |
| `backend_base_url`, `backend_port`, `frontend_port` | Adressen (127.0.0.1, 8000, 8001) |
| `database_path` | SQLite-Datei (`Backend/data/dividendlife.db`) |

Die Konfiguration enthält keine Passwörter oder Schlüssel.

### Geheimer JWT-Schlüssel

Der JWT-Schlüssel wird über die Umgebungsvariable `DIVIDENDLIFE_SECRET_KEY`
bereitgestellt und niemals im Quellcode gespeichert.

* **Zentraler Start (`python main.py`):** Ist keine gültige Variable gesetzt
  (mindestens 32 Byte, keine Leerzeichen), erzeugt `main.py` für diesen Lauf einen
  zufälligen Schlüssel und vererbt ihn nur an Backend und Frontend. Er wird nicht
  gespeichert und nicht ausgegeben. **Folge:** Nach einem Neustart sind alte
  Anmeldungen ungültig; der Benutzer meldet sich neu an.
* **Dauerhafter Schlüssel:** Soll die Anmeldung einen Neustart überdauern, den
  Schlüssel selbst setzen:

```powershell
$env:DIVIDENDLIFE_SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
```

Die Variable gilt für die aktuelle PowerShell-Sitzung und daraus gestartete Prozesse.

## 7. Starten und Beenden der Anwendung

### 7.1 Zentraler Start (empfohlen)

```powershell
python main.py
```

`main.py` liest die Ports aus `config.json`, prüft, ob sie frei sind (belegte Ports
werden gemeldet, fremde Prozesse nie beendet), startet das Backend, wartet auf
`/health`, startet das Frontend und öffnet den Browser. Ohne Browser:
`python main.py --no-browser`. **Beenden:** Strg+C beendet beide Prozesse.

Anwendung: http://127.0.0.1:8001/login

### 7.2 Getrennter Start (zwei Terminals)

```powershell
# Terminal 1 (Schlüssel vorher setzen, siehe oben)
python -m uvicorn Backend.main:app --host 127.0.0.1 --port 8000

# Terminal 2
python -m uvicorn Frontend.main:app --host 127.0.0.1 --port 8001
```

* Backend-Status: http://127.0.0.1:8000/health
* Swagger: http://127.0.0.1:8000/docs, ReDoc: http://127.0.0.1:8000/redoc

Die Datenbank wird beim Start automatisch initialisiert.

### 7.3 Externe Daten (TraderFox)

Im ausgelieferten Zustand ist `external_data_updates_enabled` auf `true` gesetzt. Das
Backend ruft dann Kurse alle 20 Sekunden (Mo–Fr 09:00–17:30 Uhr) und Dividenden
täglich um 18:00 Uhr ab. **Beim Start** werden Aktienliste und Dividenden einmal
geladen, auch außerhalb der Handelszeit, damit die Übersicht nicht leer ist. Zum
Abschalten den Wert auf `false` setzen. **Nutzungsbedingungen (keine Rechtsberatung):** Die AGB von TraderFox
(traderfox.de, Stand November 2021) wurden am 27.11.2026 vollständig gelesen, aber nicht
juristisch bewertet. Sie nennen die Informationen "ausschließlich zur privaten
Nutzung bestimmt" und untersagen die "Weitergabe an Dritte ohne ausdrückliche
Zustimmung". Regeln zu automatisierten Abrufen enthalten sie nicht; `robots.txt`
lieferte keine Regeln. Die Autorin hat die Nutzung für dieses lokale, nicht
kommerzielle Studienprojekt als akzeptabel eingestuft. Eine ausdrückliche Erlaubnis
von TraderFox liegt **nicht** vor. Wer die Anwendung weitergibt oder öffentlich
betreibt, muss die Nutzungsrechte selbst klären. Die Anwendung bietet keine
Anlageberatung.

## 8. Projektstruktur

```text
Project/
├── main.py                  zentraler Start (Backend + Frontend)
├── config.json              zentrale Konfiguration
├── requirements.txt         Python-Abhängigkeiten (gepinnt)
├── README.md
├── Backend/
│   ├── main.py              FastAPI-App, Lebenszyklus, Health-Check
│   ├── config.py, database.py, database_types.py
│   ├── api/                 REST-Router (auth, users, dashboard, stocks,
│   │                        portfolio, dividends, expenses), Fehlerbehandlung
│   ├── models/              8 SQLAlchemy-Modelle
│   ├── schemas/             Pydantic-Modelle
│   ├── services/            Geschäftslogik (User, Bank, Portfolio, Dividend,
│   │                        Expense, Stock)
│   ├── tasks/scheduler.py   Hintergrundaufgaben (APScheduler)
│   └── data/                SQLite-Datenbank
├── Frontend/
│   ├── main.py, api_client.py   Seiten, Datenrouten, Backend-Kommunikation
│   ├── templates/           Jinja2: base, login, register, dashboard, stocks,
│   │                        buy, sell, portfolio, dividends, transactions, settings
│   └── static/
│       ├── css/style.css
│       ├── js/              api, session, auth, formatters, common, dashboard,
│       │                    stocks, trade, portfolio, dividends,
│       │                    transactions, settings
│       └── vendor/chartjs/  Chart.js 4.4.9 (lokal, MIT-Lizenz)
└── tests_manual/            einmalige Prüfskripte (siehe Abschnitt 11)
```

Diagramme: `../Doc/Mermaid/` (Ordnername laut Aufgabenstellung).

## 9. Datenbank

Die Anwendung verwendet eine SQLite-Datenbank.

Die Datenbankdatei befindet sich unter:

    Backend/data/dividendlife.db

Die Datenbankanbindung erfolgt über SQLAlchemy.
Geldbeträge werden in der Datenbank als ganzzahlige Centbeträge gespeichert und in Python als Decimal verarbeitet.
Persönliche monatliche Ausgaben werden in der Tabelle expenses gespeichert. Jede Ausgabe ist einem Benutzer zugeordnet.

Ausgaben dienen der Berechnung des Deckungsgrades durch erwartete Dividendeneinnahmen. Sie werden nicht vom virtuellen Guthaben abgezogen.

Historische Aktienkurse werden in der Tabelle
stock_price_history gespeichert. Die Speicherung ist an Handelstagen um 09:00 Uhr und 17:30 Uhr vorgesehen. Der geplante und der tatsächliche Erfassungszeitpunkt werden getrennt gespeichert. Die historischen Kurse dienen der Darstellung von Aktienkursentwicklungen und werden zentral für alle Benutzer verwaltet.

Historische Portfoliowerte werden in der Tabelle
portfolio_history gespeichert. Die Erfassung ist bei der Registrierung, nach Aktienkäufen und Aktienverkäufen sowie täglich um 17:30 Uhr  vorgesehen. Der Portfoliowert umfasst ausschließlich den Wert der gehaltenen Aktien und nicht das verfügbare virtuelle Guthaben.

Benutzersitzungen werden in der Tabelle user_sessions
gespeichert. Jede Sitzung besitzt eine zufällig erzeugte eindeutige
Sitzungs-ID sowie einen Erstellungs- und Ablaufzeitpunkt. Die Sitzungsverwaltung ermöglicht die Überprüfung angemeldeter Benutzer und die vorzeitige Ungültigkeit von Anmeldetokens, beispielsweise bei einer Abmeldung.

**Datenbank im Repository und lokaler Datenbestand**

Die SQLite-Datei `Backend/data/dividendlife.db` ist **nicht Teil des Repositorys**
(`.gitignore`), weil sie bei der Entwicklung Testkonten mit Namen und Geburtsdaten
enthielt. Beim ersten Start legt die Anwendung eine neue, leere Datenbank an (siehe
Datenbankinitialisierung) und lädt bei aktivierten externen Abrufen
(`external_data_updates_enabled`) die 40 DAX-Aktien samt Kursen und Dividenden von
TraderFox. Das braucht eine Internetverbindung. Ein frischer Klon wurde so am
30.11.2026 getestet: 40 Aktien, 38 mit Dividende, Startguthaben 13.000 €.

Ein lokaler Datenbestand aus der Entwicklung (Entwicklungs-Benutzer mit virtuellen
Käufen) liegt nur auf dem Entwicklungsrechner. Die früheren fiktiven Testaktien TSTA
bis TSTE wurden am 30.11.2026 entfernt; die Sicherungsdateien (`.bak`) der
Entwicklung wurden gelöscht.

**Datenbankinitialisierung**

Die Datenbank wird mithilfe der Funktion init_db() aus Backend/database.py initialisiert. Dabei werden fehlende Datenbanktabellen automatisch
erstellt. Bereits vorhandene Tabellen und ihre Daten bleiben erhalten.

Die Datenbank besteht aus folgenden acht Tabellen:

- users
- stocks
- portfolio_positions
- transactions
- expenses
- stock_price_history
- portfolio_history
- user_sessions

Die Fremdschlüsselüberprüfung wird für jede durch
das Backend aufgebaute Datenbankverbindung aktiviert.
### Transaktionssicherheit

Die SQLite-Datenbankverbindung verwendet den modernen Transaktionsmodus mit autocommit=False.
Fremdschlüsselprüfungen werden bei jeder neuen Datenbankverbindung aktiviert.

Guthabenänderungen, Depotpositionen und Transaktionen können innerhalb einer gemeinsamen Datenbanktransaktion gespeichert oder zurückgesetzt werden.
Interne Service-Methoden verwenden flush(), führen jedoch keinen eigenständigen Commit durch.

## 10. Schnittstellen (REST-API, Präfix `/api/v1`)

Die vollständige interaktive Dokumentation liegt bei laufendem Backend unter
http://127.0.0.1:8000/docs.

| Bereich | Endpunkte |
|---|---|
| Authentifizierung | `POST /auth/register`, `POST /auth/login`, `POST /auth/logout` |
| Benutzer | `GET /users/me`, `PUT /users/me/name`, `PUT /users/me/password`, `DELETE /users/me` |
| Dashboard | `GET /dashboard` |
| Aktien | `GET /stocks`, `GET /stocks/{id}`, `GET /stocks/{id}/history` |
| Portfolio | `GET /portfolio`, `GET /portfolio/positions`, `GET /portfolio/transactions`, `GET /portfolio/history` |
| Handel | `GET /portfolio/buy/{stock_id}`, `POST /portfolio/buy`, `GET /portfolio/sell/{position_id}`, `POST /portfolio/sell` |
| Dividenden | `GET /portfolio/dividends?period=MONTHLY\|QUARTERLY\|YEARLY` |
| Ausgaben | `GET/POST /expenses`, `PUT/DELETE /expenses/{id}` |
| Technisch | `GET /`, `GET /health` |

Das Frontend reicht freigegebene Pfade über `/data/...` weiter (Whitelist in
`Frontend/main.py`).

## 11. Tests

**Beschriebene Tests (Pflicht laut Aufgabenstellung):** Die Testfälle stehen in den
Docstrings bzw. Dokumentationskommentaren jeder Funktion (mindestens zwei).

**Zusätzliche einmalige Prüfskripte** (`tests_manual/`, ohne Eingriff in die
produktive Datenbank, mit simulierten Kursen):

```powershell
python tests_manual/run_trade_tests.py       # Handel, Fehlercodes, Rechenbeispiele
python tests_manual/run_frontend_tests.py    # Seiten und Datenrouten
python tests_manual/run_external_tests.py    # Dividenden-Parsing und Scheduler
# Browsertest: python tests_manual/e2e/e2e_server.py --no-refresh, dann node tests_manual/e2e/e2e_browser.js
node tests_manual/js_unit_test.js            # Cent-Umrechnung
```

Der Browsertest (`tests_manual/e2e/`) benötigt `npm install jsdom`. Die Ergebnisse
und die ausstehenden manuellen Tests stehen in
`../Doc/6-test_und_inbetriebnahme.md`.

## 12. Bekannte Einschränkungen

* **Dividenden sind eine Näherung:** TraderFox liefert nur eine Jahresrendite in
  Prozent, keinen Betrag und keinen Rhythmus. Die Dividende je Aktie wird als
  Kurs × letzte bekannte Rendite geschätzt; der Ausschüttungsrhythmus bleibt
  unbekannt. Siehe Test-Dokumentation, Kapitel 8.
* Käufe und Verkäufe sind nur möglich, wenn der Kurs höchstens `max_price_age`
  Sekunden alt ist (praktisch nur während der Börsenzeiten).
* Börsenfeiertage werden nicht berücksichtigt.
* Das Dashboard lädt beim Öffnen sofort und danach alle 20 Sekunden. Bleibt es in
  einem anderen Browser-Tab offen, während woanders gekauft wird, zeigt dieser Tab
  den neuen Stand erst beim nächsten Abruf (bis zu 20 Sekunden).
* **Bekannter Befund (unbehoben):** Im Backend kann ein Schreibzugriff mit
  `database is locked` abbrechen, wenn er gleichzeitig mit einer Kursaktualisierung
  läuft. Siehe Test-Dokumentation, Kapitel 9, Punkt 13. Bisher nur unter Linux gemessen.
* Simulation ohne Anlageberatung; keine echten Transaktionen.
* Keine ausdrückliche Erlaubnis von TraderFox für den automatischen Abruf (siehe 7.3).
* Der Ausreißerschutz gegen falsche Kurse einzelner Börsenplätze ist nicht umgesetzt.

## 13. Dokumentation und KI-Hinweise

Die Dokumentation liegt im Ordner `Dokumentation`: Aufgabenstellung,
Systemanalyse, Anforderungsanalyse, technische Spezifikation,
Frontend-Implementierung, Test und Inbetriebnahme, Mermaid-Diagramme, KI-Log und
KI-Reflexion. Datenquelle: TraderFox (markets.traderfox.com). Chart.js steht unter
der MIT-Lizenz (`Frontend/static/vendor/chartjs/LICENSE.md`).

KI-Unterstützung wurde eingesetzt und im KI-Log dokumentiert. Die Ergebnisse
wurden geprüft; Schwächen stehen in der KI-Reflexion.
