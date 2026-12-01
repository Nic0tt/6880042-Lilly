# 4 – Technische Spezifikation

Die technische Spezifikation baut auf den Ergebnissen der Aufgabenstellung, der Systemanalyse und der Anforderungsanalyse auf.

Während in den vorherigen Phasen festgelegt wurde, welche Funktionen DividendLife bereitstellen soll, wird in dieser Phase beschrieben, wie diese Anforderungen technisch umgesetzt werden. Hierfür werden die technische Architektur, die benötigten Technologien und die Klassen festgelegt. Deren Verantwortlichkeiten, die Methoden, die Datenbankstruktur sowie die Schnittstellen zwischen den einzelnen Komponenten spielen dabei auch eine wichtige Rolle.

## 1. Technische Gesamtarchitektur

DividendLife wird nach dem Prinzip einer Drei-Schichten-Architektur (Three-Tier Architecture) aufgebaut. Dabei wird die Anwendung in drei technische Schichten unterteilt.

| Schicht | Bestandteil | Verantwortlichkeit |
|---|---|---|
| Präsentationsschicht | Frontend | Darstellung der Benutzeroberfläche und Entgegennahme von Benutzereingaben |
| Anwendungsschicht | Backend | Verarbeitung von Anfragen, Durchführung von Berechnungen und Verwaltung der Anwendungslogik |
| Datenschicht | Datenbank | Dauerhafte Speicherung und Bereitstellung der benötigten Daten |

Das Frontend und das Backend werden unabhängig voneinander gestartet. Die Kommunikation zwischen beiden erfolgt über eine durch FastAPI bereitgestellte Schnittstelle.

Der Zugriff auf die SQLite-Datenbank erfolgt ausschließlich über das Backend mithilfe von SQLAlchemy. Zusätzlich wird TraderFox als externe Datenquelle an das Backend angebunden. TraderFox ist dabei kein Bestandteil der drei internen Schichten, sondern ein externes System.

Durch diese Architektur werden die Darstellung, die Verarbeitung und die Speicherung der Daten voneinander getrennt. Dadurch bleibt die Anwendung übersichtlich, wartbar und erweiterbar.

### Schaubild der technischen Gesamtarchitektur

```mermaid
flowchart TD
    U["Benutzer"]
    F["Frontend<br/>Benutzeroberfläche"]
    B["Backend<br/>Python und FastAPI"]
    DB[("Datenbank<br/>SQLite")]
    T["TraderFox"]

    U <-->|"Interaktion"| F
    F <-->|"HTTP-Anfragen und Antworten"| B
    B <-->|"SQLAlchemy"| DB
    B <-->|"Aktien- und Dividendeninformationen"| T

    classDef frontend fill:#dceeff,stroke:#3985c9,stroke-width:2px,color:#17324d
    classDef backend fill:#e2f2dc,stroke:#559b50,stroke-width:2px,color:#214b20
    classDef external fill:#eee0f8,stroke:#9665b5,stroke-width:2px,color:#482d5d
    classDef database fill:#fff0d5,stroke:#d97706,stroke-width:2px,color:#78350f

    class F frontend
    class B backend
    class T external
    class DB database
```

**Legende:**

| Darstellung | Bedeutung |
|---|---|
| Blau | Präsentationsschicht (Frontend) |
| Grün | Anwendungsschicht (Backend) |
| Orange | Datenschicht (Datenbank) |
| Violett | Externe Datenquelle |
| Pfeile | Kommunikation und Datenaustausch |

## 2. Auswahl der Technologien

Für die technische Umsetzung von DividendLife werden verschiedene Programmiersprachen, Frameworks, Bibliotheken und Entwicklungswerkzeuge verwendet. Die Kombination dieser Technologien wird als Technologie-Stack bezeichnet.

Bei der Auswahl werden sowohl die Vorgaben der Aufgabenstellung als auch die individuellen Anforderungen von DividendLife berücksichtigt.

### 2.1 Bereits festgelegte Technologien

Ein Teil der benötigten Technologien wurde bereits in der Aufgabenstellung festgelegt. Diese bilden die Grundlage für die technische Umsetzung.

| Technologie | Verwendung |
|---|---|
| Python | Umsetzung der Anwendungslogik und Berechnungen |
| FastAPI | Bereitstellung der Schnittstelle zwischen Frontend und Backend |
| SQLAlchemy | Anbindung und Zugriff auf die Datenbank |
| SQLite | Dauerhafte Speicherung der Anwendungsdaten |
| DBeaver | Betrachtung und Verwaltung der Datenbank |
| Visual Studio Code | Entwicklungsumgebung für die Erstellung der Anwendung |
| Markdown | Erstellung der Projektdokumentation |
| Mermaid | Erstellung der Architektur- und Ablaufdiagramme |
| Junja2 | Template-Engine zur Erstellung dynamischer HTML-Seiten |

### 2.2 Weitere Technologien

Ergänzend zu den bereits festgelegten Technologien werden weitere Technologien benötigt, um die einzelnen Funktionen von DividendLife umzusetzen.
Dazu gehören insbesondere die Erstellung der Benutzeroberfläche, die Darstellung von Diagrammen, der Abruf externer Aktieninformationen sowie die sichere Verwaltung der Benutzerkonten.

### 2.2.1 Frontend

Die Benutzeroberfläche von DividendLife wird als browserbasierte Webanwendung umgesetzt.

Für die Erstellung des Frontends werden folgende Technologien verwendet:

- HTML für den Aufbau der Benutzeroberfläche.
- CSS für die optische Gestaltung.
- JavaScript für interaktive Funktionen und automatische Aktualisierungen.
- Python für die dynamische Bereitstellung der Webseiten.

Das Frontend wird unabhängig vom Backend gestartet. Die Kommunikation mit dem Backend erfolgt ausschließlich über die bereitgestellte Schnittstelle. Durch diese Umsetzung kann die Benutzeroberfläche individuell gestaltet und an die Anforderungen von DividendLife angepasst werden.

### 2.2.2 Datenabruf und -darstellung

Für den Abruf der externen Aktien- und Dividendeninformationen von TraderFox wird die Python-Bibliothek Requests verwendet. Bei Bedarf wird BeautifulSoup zur Extraktion der benötigten Informationen eingesetzt.

Für die Darstellung der historischen Aktienkurse und der Portfolioentwicklung wird die JavaScript-Bibliothek Chart.js verwendet. Diese ermöglicht die Erstellung interaktiver Liniendiagramme und die gleichzeitige Darstellung mehrerer Aktienkurse.


### 2.2.3 Sicherheit und Datenvalidierung

Für die Authentifizierung der Benutzer werden JWT-Tokens mithilfe der Python-Bibliothek python-jose verwendet.

Die sichere Speicherung der Passwörter erfolgt mithilfe von bcrypt. Passwörter werden dabei ausschließlich als Hashwerte gespeichert.
Zur Überprüfung der übermittelten Daten wird Pydantic v2 eingesetzt. Dadurch können ungültige Eingaben erkannt und abgelehnt werden.

### 2.2.4 Ausführung und Automatisierung

Für die Ausführung der beiden FastAPI-Anwendungen wird Uvicorn verwendet.

Die zeitgesteuerten Aufgaben werden mithilfe der Python-Bibliothek APScheduler umgesetzt. Dazu gehören die regelmäßige Aktualisierung der Aktienkurse sowie die automatische Speicherung der historischen Aktienkurse und Portfoliowerte.

## 3. Klassen und ihre Verantwortlichkeiten

Auf Grundlage der Systemanalyse und der Anforderungsanalyse werden die benötigten Klassen für die objektorientierte Umsetzung von DividendLife festgelegt.

Dabei wird zwischen Datenmodellen und Serviceklassen unterschieden. Datenmodelle bilden die benötigten Daten ab, während Serviceklassen die Verarbeitung der Daten und die Durchführung der Funktionen übernehmen.

### 3.1 Übersicht der benötigten Klassen

**Datenmodelle**

| Klasse | Verantwortlichkeit |
|---|---|
| User | Benutzerdaten und virtuelles Guthaben |
| Stock | Aktien- und Dividendeninformationen |
| PortfolioPosition | Einzelne Kaufposition eines Benutzers |
| Transaction | Durchgeführte Aktienkäufe und -verkäufe |
| Expense | Monatliche Ausgabenposten |
| StockPriceHistory | Historische Aktienkurse |
| PortfolioHistory | Historische Portfoliowerte |

**Serviceklassen**

| Klasse | Verantwortlichkeit |
|---|---|
| UserService | Registrierung, Anmeldung, Passwortsicherheit und Benutzerverwaltung |
| StockService | Abruf, Aktualisierung und Verwaltung der Aktieninformationen |
| BankService | Verwaltung des virtuellen Guthabens |
| PortfolioService | Aktienkäufe, Aktienverkäufe, Bestandsverwaltung und Gewinn- und Verlustberechnung |
| DividendService | Dividendenberechnung und Deckungsgradberechnung |
| ExpenseService | Verwaltung und Berechnung der monatlichen Ausgaben |

**Weitere technische Klassen**

| Klasse | Bereich | Aufgabe |
|---|---|---|
| UserSession | Backend / Datenmodell | Verwaltung der Benutzersitzungen |
| Scheduler | Backend | Automatische Ausführung zeitgesteuerter Hintergrundaufgaben |
| APIClient | Frontend | Zentrale HTTP-Kommunikation mit dem Backend |
| Pydantic-Modelle | Backend / API | Strukturierung und Validierung der übertragenen Daten |

Die Pydantic-Modelle stellen eine Gruppe mehrerer technischer Klassen dar. Ihre vollständige Definition erfolgt bei der Spezifikation der API-Schnittstellen.

Eng zusammengehörige Aufgaben werden innerhalb einer Klasse gebündelt, um die Anzahl der Klassen und die Komplexität der Anwendung möglichst gering zu halten.

#### Zusammenspiel der Serviceklassen

Das folgende Schaubild stellt die grundlegenden Abhängigkeiten zwischen den Serviceklassen dar. Es verdeutlicht, welche Klassen zusammenarbeiten, um die Funktionen von DividendLife umzusetzen.

```mermaid
flowchart TD
    U["UserService"]
    S["StockService"]
    B["BankService"]
    P["PortfolioService"]
    D["DividendService"]
    E["ExpenseService"]

    U -->|"Startkapital bereitstellen"| B
    P -->|"Aktuelle Aktienkurse abrufen"| S
    P -->|"Guthaben verwalten"| B
    D -->|"Aktienbestände abrufen"| P
    D -->|"Dividendeninformationen abrufen"| S
    D -->|"Monatliche Ausgaben abrufen"| E

    classDef backend fill:#e2f2dc,stroke:#559b50,stroke-width:2px,color:#214b20

    class U,S,B,P,D,E backend
```

**Legende:**

| Darstellung | Bedeutung |
|---|---|
| Grün | Serviceklasse des Backends |
| Pfeil | Abhängigkeit zwischen zwei Serviceklassen |

**Klassendiagramm – Gesamtübersicht**

Das folgende Klassendiagramm veranschaulicht die Klassenstruktur von DividendLife und die Abhängigkeiten zwischen den einzelnen Klassen.

```mermaid
classDiagram
    direction TB

    %% Technische Klassen
    class APIClient
    class Scheduler

    %% Serviceklassen
    class UserService
    class StockService
    class BankService
    class PortfolioService
    class DividendService
    class ExpenseService

    %% Datenmodelle
    class User
    class UserSession
    class Stock
    class PortfolioPosition
    class Transaction
    class Expense
    class StockPriceHistory
    class PortfolioHistory

    %% Abhängigkeiten des APIClients
    APIClient ..> UserService
    APIClient ..> StockService
    APIClient ..> PortfolioService
    APIClient ..> DividendService
    APIClient ..> ExpenseService
    APIClient ..> BankService

    %% Abhängigkeiten des Schedulers
    Scheduler ..> StockService
    Scheduler ..> PortfolioService
    Scheduler ..> UserSession

    %% Beziehungen zwischen den Serviceklassen
    UserService --> BankService
    UserService --> PortfolioService
    PortfolioService --> BankService
    PortfolioService --> StockService
    DividendService --> PortfolioService
    DividendService --> StockService
    DividendService --> ExpenseService

    %% Abhängigkeiten von Datenmodellen
    UserService ..> User
    UserService ..> UserSession
    BankService ..> User
    StockService ..> Stock
    StockService ..> StockPriceHistory
    PortfolioService ..> PortfolioPosition
    PortfolioService ..> Transaction
    PortfolioService ..> PortfolioHistory
    ExpenseService ..> Expense

    %% Farbgestaltung
    style APIClient fill:#dfeafa,stroke:#648bb9,color:#222

    style Scheduler fill:#e4f1e5,stroke:#65926b,color:#222
    style UserService fill:#e4f1e5,stroke:#65926b,color:#222
    style StockService fill:#e4f1e5,stroke:#65926b,color:#222
    style BankService fill:#e4f1e5,stroke:#65926b,color:#222
    style PortfolioService fill:#e4f1e5,stroke:#65926b,color:#222
    style DividendService fill:#e4f1e5,stroke:#65926b,color:#222
    style ExpenseService fill:#e4f1e5,stroke:#65926b,color:#222

    style User fill:#fff0dc,stroke:#c48d46,color:#222
    style UserSession fill:#fff0dc,stroke:#c48d46,color:#222
    style Stock fill:#fff0dc,stroke:#c48d46,color:#222
    style PortfolioPosition fill:#fff0dc,stroke:#c48d46,color:#222
    style Transaction fill:#fff0dc,stroke:#c48d46,color:#222
    style Expense fill:#fff0dc,stroke:#c48d46,color:#222
    style StockPriceHistory fill:#fff0dc,stroke:#c48d46,color:#222
    style PortfolioHistory fill:#fff0dc,stroke:#c48d46,color:#222
```

**Legende:**

- Blau: Frontend
- Grün: Backend
- Orange: Datenmodelle
- Durchgezogene Pfeile: Beziehungen zwischen Serviceklassen
- Gestrichelte Pfeile: Abhängigkeiten

### 3.2 Datenmodelle

Die Datenmodelle bilden die Informationen ab, die für die Funktionen von DividendLife benötigt werden. Für jedes Datenmodell werden die Attribute und deren Datentypen festgelegt.

#### 3.2.1 User

Die Klasse User bildet das Benutzerkonto sowie das virtuelle Guthaben des Benutzers ab.

**Attribute**

| Attribut | Datentyp | Beschreibung |
|---|---|---|
| user_id| int | Eindeutige Benutzer-ID |
| full_name | str | Vollständiger Name des Benutzers |
| birth_date | date | Geburtsdatum des Benutzers |
| username | str | Eindeutiger Benutzername |
| password_hash | str | Hashwert des Passworts |
| cash_balance | Decimal | Aktuell verfügbares virtuelles Guthaben |
| starting_capital | Decimal | Ursprüngliches Startkapital von 13.000 € |

**Besonderheiten**

- Die Benutzer-ID wird automatisch vergeben.
- Der Benutzername muss eindeutig sein.
- Das Passwort wird ausschließlich als Hashwert gespeichert.(Das bei der Registrierung erneut eingegebene Passwort dient nur zur Überprüfung und wird nicht gespeichert.)
- Das Startkapital bleibt unverändert, während sich das verfügbare Guthaben durch Aktienkäufe und -verkäufe verändert.

**Methoden**

Das Datenmodell besitzt keine eigenen fachlichen Methoden. Die Benutzerverwaltung und die Verwaltung des virtuellen Guthabens erfolgen durch den UserService und den BankService.

#### 3.2.2 Stock

Die Klasse Stock bildet die Aktien der DAX-Unternehmen sowie deren aktuelle Kurs- und Dividendeninformationen ab. Die Informationen werden zentral gespeichert und stehen allen Benutzern gleichermaßen zur Verfügung.

**Attribute**

| Attribut | Datentyp | Beschreibung |
|---|---|---|
| stock_id | int | Eindeutige Aktien-ID |
| company_name | str | Name des Unternehmens |
| ticker | str | Aktienkürzel |
| current_price | Decimal | Zuletzt erfolgreich abgerufener Aktienkurs |
| previous_close | Decimal | Vorheriger Schlusskurs |
| annual_dividend | Decimal | Jährliche Brutto-Dividende pro Aktie |
| dividend_frequency | str | Ausschüttungsrhythmus |
| last_updated | datetime | Zeitpunkt der letzten erfolgreichen Kursaktualisierung |
| dividend_updated | datetime | Zeitpunkt der letzten erfolgreichen Dividendenaktualisierung |

**Besonderheiten**

- Die Aktien-ID wird automatisch vergeben.
- Das Aktienkürzel muss eindeutig sein.
- Die Aktieninformationen werden unabhängig von einzelnen Benutzerkonten gespeichert.
- Bei einem fehlgeschlagenen Datenabruf bleiben die zuletzt erfolgreich gespeicherten Informationen erhalten.
- Bei Aktien ohne Dividendenausschüttung beträgt die jährliche Dividende 0 €. Fehlende Dividendeninformationen werden hingegen nicht als 0 € interpretiert.
- **Abweichung der Umsetzung (27.11.2026):** TraderFox liefert nur eine Dividendenrendite in Prozent, keinen Betrag und keinen Rhythmus. `annual_dividend` wird daher in `StockService.update_dividend_data()` als Näherung berechnet: aktueller Kurs × neueste bekannte Jahresrendite ÷ 100, gerundet auf zwei Nachkommastellen. Renditen über `MAX_PLAUSIBLE_YIELD` (15 %) werden verworfen. `dividend_frequency` bleibt `NULL`. Der Wert ist ein historisch begründeter Schätzwert, keine Unternehmensankündigung.
- **Abweichung der Umsetzung (27.11.2026):** Die Spezifikation nennt Aktienabrufe nur während der Handelszeiten (Montag bis Freitag, 09:00 bis 17:30 Uhr). Beim Start des Backends wird die Aktienliste zusätzlich **einmal außerhalb der Handelszeit** geladen (`Scheduler.start()`, `_update_stock_data(force=True)`), damit eine neue Datenbank nicht bis zur Börsenöffnung leer bleibt. Das Erstladen erfolgt nach dem Nachholen verpasster Speicherzeitpunkte, damit ein nächtlich geladener Kurs nicht rückwirkend als Kurs eines Speicherzeitpunkts gespeichert wird. Aktien ohne Eintrag in `stock_metadata` (z. B. fiktive Testaktien) werden beim Dividendenabruf ohne Fehler übersprungen.
- **Abweichung der Umsetzung (27.11.2026):** Die Adressen verwenden `127.0.0.1` statt `localhost`, um eine mögliche IPv6-Auflösung unter Windows zu vermeiden. Der Nutzen ist nicht gemessen.
- Historische Aktienkurse werden separat in StockPriceHistory gespeichert.
- Kursveränderungen in Euro und Prozent sowie die Dividendenrendite werden nicht separat gespeichert, sondern anhand der vorhandenen Attribute berechnet.
- Über price_update_successful wird gespeichert, ob der letzte Abruf des Aktienkurses erfolgreich war.
- Bei einem fehlgeschlagenen Kursabruf wird price_update_successful auf False gesetzt. Der zuletzt erfolgreich abgerufene Aktienkurs und dessen Aktualisierungszeitpunkt bleiben erhalten.
- Bei einem erfolgreichen Kursabruf wird price_update_successful auf True gesetzt.
- Noch nicht verfügbare Aktien- und Dividendeninformationen werden mit None gekennzeichnet.
- Eine nachweislich nicht vorhandene Dividendenausschüttung wird mit 0 € gespeichert und von unbekannten Dividendeninformationen unterschieden.

**Methoden**

Das Datenmodell besitzt keine eigenen fachlichen Methoden. Der Abruf, die Aktualisierung und die Verarbeitung der Aktieninformationen erfolgen durch den StockService.

#### 3.2.3 PortfolioPosition

Die Klasse PortfolioPosition bildet eine einzelne Kaufposition eines Benutzers ab. Jeder Aktienkauf wird als eigenständige Kaufposition gespeichert.

**Attribute**

| Attribut | Datentyp | Beschreibung |
|---|---|---|
| position_id | int | Eindeutige ID der Kaufposition |
| user_id | int | ID des zugehörigen Benutzers |
| stock_id | int | ID der gekauften Aktie |
| purchase_date | datetime | Datum und Uhrzeit des Aktienkaufs |
| original_quantity | int | Ursprünglich gekaufte Aktienanzahl |
| remaining_quantity | int | Anzahl der noch gehaltenen Aktien |
| purchase_price | Decimal | Ursprünglicher Kaufpreis pro Aktie |
| price_update_successful | bool | Gibt an, ob der letzte Abruf des Aktienkurses erfolgreich war. |

**Besonderheiten**

- Die ID der Kaufposition wird automatisch vergeben.
- Über die user_id wird die Kaufposition dem jeweiligen Benutzer zugeordnet.
- Über die stock_id wird die Kaufposition der jeweiligen Aktie zugeordnet.
- Jeder Aktienkauf erzeugt eine neue Kaufposition.
- Die ursprünglich gekaufte Aktienanzahl und der ursprüngliche Kaufpreis bleiben unverändert.
- Bei einem Aktienverkauf wird die verbleibende Aktienanzahl entsprechend reduziert.
- Die verbleibende Aktienanzahl darf weder negativ sein noch die ursprünglich gekaufte Aktienanzahl überschreiten.
- Vollständig verkaufte Kaufpositionen bleiben mit einer verbleibenden Aktienanzahl von 0 gespeichert, werden jedoch nicht mehr in der Portfolioübersicht angezeigt.
- Gesamtkaufpreise, aktuelle Positionswerte sowie nicht realisierte Gewinne und Verluste werden anhand der vorhandenen Attribute berechnet und nicht separat gespeichert.

**Methoden**

Das Datenmodell besitzt keine eigenen fachlichen Methoden. Die Verwaltung der Kaufpositionen sowie die zugehörigen Berechnungen erfolgen durch den PortfolioService.

#### 3.2.4 Transaction

Die Klasse Transaction bildet sämtliche durchgeführten Aktienkäufe und -verkäufe eines Benutzers ab und dient als Grundlage für die Transaktionshistorie.

**Attribute**

| Attribut | Datentyp | Beschreibung |
|---|---|---|
| transaction_id | int | Eindeutige Transaktions-ID |
| position_id | int | ID der zugehörigen Kaufposition |
| transaction_type | str | Art der Transaktion |
| transaction_date | datetime | Datum und Uhrzeit der Transaktion |
| quantity | int | Anzahl der gehandelten Aktien |
| transaction_price | Decimal | Ausgeführter Preis pro Aktie |
| total_amount | Decimal | Tatsächlich abgebuchter oder gutgeschriebener Gesamtbetrag |

**Besonderheiten**

- Die Transaktions-ID wird automatisch vergeben.
- Über die position_id wird die Transaktion der jeweiligen Kaufposition zugeordnet.
    - Die Zuordnung zum Benutzer und zur Aktie erfolgt dadurch über die zugehörige Kaufposition.
- Für transaction_type sind ausschließlich die Werte BUY (Kauf) und SELL (Verkauf) zulässig.
- Jeder erfolgreich durchgeführte Aktienkauf und -verkauf erzeugt eine neue Transaktion.
- Die Anzahl der gehandelten Aktien muss eine positive ganze Zahl sein.
- Der Gesamtbetrag wird gespeichert, um den tatsächlich gebuchten Betrag einschließlich möglicher Rundungen nachvollziehen zu können.
- Abgeschlossene Transaktionen bleiben unverändert.
- Realisierte Gewinne und Verluste in Euro und Prozent werden bei Verkaufstransaktionen anhand der gespeicherten Transaktionsdaten und des ursprünglichen Kaufpreises berechnet.

**Methoden**

Das Datenmodell besitzt keine eigenen fachlichen Methoden. Die Erstellung der Transaktionen sowie die Berechnung der realisierten Gewinne und Verluste erfolgen durch den PortfolioService.

#### 3.2.5 Expense

Die Klasse Expense bildet einen einzelnen monatlichen Ausgabenposten eines Benutzers ab und dient als Grundlage für die Berechnung der gesamten monatlichen Ausgaben und des Deckungsgrads.

**Attribute**

| Attribut | Datentyp | Beschreibung |
|---|---|---|
| expense_id | int | Eindeutige ID des Ausgabenpostens |
| user_id | int | ID des zugehörigen Benutzers |
| expense_name | str | Individuelle Bezeichnung des Ausgabenpostens |
| monthly_amount | Decimal | Monatlicher Ausgabenbetrag in Euro |

**Besonderheiten**

- Die Ausgaben-ID wird automatisch vergeben.
- Über die user_id wird der Ausgabenposten dem jeweiligen Benutzer zugeordnet.
    - Jeder Benutzer kann ausschließlich seine eigenen Ausgaben verwalten.
- Jede Ausgabenbezeichnung darf pro Benutzer nur einmal vorkommen.
- Der monatliche Ausgabenbetrag muss größer als 0 € sein und darf maximal zwei Nachkommastellen besitzen.
- Ausgabenposten können hinzugefügt, bearbeitet und gelöscht werden.
    - Nicht mehr benötigte Ausgabenposten werden vollständig aus der Datenbank entfernt.
- Die gesamten monatlichen Ausgaben werden anhand der einzelnen Ausgabenposten berechnet und nicht separat gespeichert.
- Die monatlichen Ausgaben werden nicht vom virtuellen Guthaben abgezogen.

**Methoden**

Das Datenmodell besitzt keine eigenen fachlichen Methoden. Die Verwaltung der Ausgabenposten sowie die Berechnung der gesamten monatlichen Ausgaben erfolgen durch den ExpenseService.

#### 3.2.6 StockPriceHistory

Die Klasse StockPriceHistory bildet die historischen Aktienkurse der DAX-Unternehmen ab und dient als Grundlage für die Darstellung der historischen Kursentwicklung in Euro und Prozent. 
Durch die zusammengesetzte Eindeutigkeitsbedingung über stock_id und scheduled_at wird ein eindeutiger Index erzeugt. Dieser verhindert doppelte historische Kurseinträge für dieselbe Aktie und denselben geplanten Zeitpunkt. Er unterstützt außerdem den Abruf aktienbezogener historischer Kurseinträge.

**Attribute**

| Attribut | Datentyp | Beschreibung |
|---|---|---|
| history_id | int | Eindeutige ID des historischen Kurseintrags |
| stock_id | int | ID der zugehörigen Aktie |
| price | Decimal | Aktienkurs zum Zeitpunkt der Erfassung |
| recorded_at | datetime | Datum und Uhrzeit der tatsächlichen Kurserfassung |
| scheduled_at | datetime | Ursprünglich vorgesehener Speicherzeitpunkt |

**Besonderheiten**

- Die ID des historischen Kurseintrags wird automatisch vergeben.
- Über die stock_id wird der historische Kurseintrag der jeweiligen Aktie zugeordnet.
- Die historischen Aktienkurse werden zentral gespeichert und stehen allen Benutzern zur Verfügung.
- Die Speicherung erfolgt an Handelstagen um 09:00 Uhr und 17:30 Uhr.
- Bei einem verpassten Speicherzeitpunkt wird die Speicherung beim nächsten Start des Backends am selben Handelstag nachgeholt.
    - Über scheduled_at wird nachvollzogen, welchem vorgesehenen Speicherzeitpunkt der Kurseintrag zugeordnet ist.
    - Dadurch werden doppelte Speicherungen bei mehrfachen Neustarts verhindert.
    - Wurden beide Speicherzeitpunkte verpasst, wird nur ein Kurseintrag für den zuletzt verpassten Speicherzeitpunkt erstellt. Der frühere Speicherzeitpunkt wird nicht mehr nachgeholt.
- Für die historische Kursdarstellung wird ausschließlich der tatsächliche Erfassungszeitpunkt recorded_at verwendet.
- Bereits gespeicherte historische Kurseinträge bleiben unverändert.
- Die prozentuale Kursentwicklung wird anhand der gespeicherten Aktienkurse berechnet und nicht separat gespeichert.

**Methoden**

Das Datenmodell besitzt keine eigenen fachlichen Methoden. Die Speicherung, Abfrage und Verarbeitung der historischen Aktienkurse erfolgen durch den StockService.

#### 3.2.7 PortfolioHistory

Die Klasse PortfolioHistory bildet die historische Wertentwicklung des gesamten Aktienportfolios eines Benutzers ab und dient als Grundlage für das Liniendiagramm auf dem Dashboard.

**Attribute**

| Attribut | Datentyp | Beschreibung |
|---|---|---|
| portfolio_history_id | int | Eindeutige ID des historischen Portfolioeintrags |
| user_id | int | ID des zugehörigen Benutzers |
| portfolio_value | Decimal | Gesamtwert der gehaltenen Aktien zum Zeitpunkt der Erfassung |
| recorded_at | datetime | Datum und Uhrzeit der tatsächlichen Erfassung |
| recording_type | str | Grund für die Speicherung des Portfoliowerts |

**Besonderheiten**

- Die ID des historischen Portfolioeintrags wird automatisch vergeben.
- Über die user_id wird der historische Portfolioeintrag dem jeweiligen Benutzer zugeordnet.
- Für recording_type sind ausschließlich folgende Werte zulässig:
    - INITIAL: Erste Speicherung bei der Registrierung.
    - DAILY: Reguläre tägliche Speicherung.
    - BUY: Speicherung nach einem Aktienkauf.
    - SELL: Speicherung nach einem Aktienverkauf.
- Bei der Registrierung wird ein erster historischer Portfolioeintrag mit einem Portfoliowert von 0 € erstellt.
- Die reguläre Speicherung erfolgt täglich um 17:30 Uhr nach der Kursaktualisierung.
    - Die Speicherung erfolgt auch an Wochenenden und Feiertagen.
    - Die Portfoliowerte werden für alle registrierten Benutzer unabhängig von ihrem Anmeldestatus gespeichert.
    - Bei einem verpassten Speicherzeitpunkt wird die Speicherung beim nächsten Start des Backends am selben Tag nachgeholt.
    - Doppelte tägliche Speicherungen werden anhand von recorded_at und recording_type verhindert.
- Nach jedem erfolgreich durchgeführten Aktienkauf oder -verkauf wird zusätzlich ein neuer historischer Portfolioeintrag erstellt.
- Bei einem fehlgeschlagenen Kursabruf werden keine historischen Portfoliowerte auf Grundlage veralteter Kursdaten gespeichert.
- Der Portfoliowert umfasst ausschließlich den Gesamtwert der aktuell gehaltenen Aktien. Das virtuelle Guthaben wird nicht berücksichtigt.
- Bereits gespeicherte historische Portfoliowerte bleiben unverändert.
- Kann nach einem erfolgreichen Aktienkauf oder -verkauf aufgrund fehlender oder nicht aktueller Aktienkurse kein zuverlässiger Portfoliowert ermittelt werden, wird auf die Erstellung des historischen Portfolioeintrags verzichtet.
- Der erfolgreich durchgeführte Aktienkauf oder -verkauf bleibt davon unberührt.

**Methoden**

Das Datenmodell besitzt keine eigenen fachlichen Methoden. Die Berechnung, Speicherung und Abfrage der historischen Portfoliowerte erfolgen durch den PortfolioService.

### 3.3 Serviceklassen

Die Serviceklassen übernehmen die fachliche Anwendungslogik von DividendLife. Sie verarbeiten die Informationen der Datenmodelle, führen Berechnungen durch und koordinieren die einzelnen Funktionen der Anwendung.

Für jede Serviceklasse werden ihre Verantwortlichkeiten, benötigten Attribute und Methoden einschließlich ihrer Übergabeparameter und Rückgabewerte festgelegt.

#### 3.3.1 UserService

Der UserService übernimmt die Benutzerverwaltung sowie die Authentifizierung und Verwaltung der Benutzersitzungen.

**Verantwortlichkeiten**

- Registrierung neuer Benutzer
- Anmeldung und Abmeldung von Benutzern
- Verwaltung und Überprüfung von Benutzersitzungen
- Validierung der Benutzereingaben
- Sicheres Hashen und Überprüfen von Passwörtern
- Erstellung und Überprüfung von JWTs
- Abfrage und Änderung persönlicher Benutzerdaten
- Änderung des Passworts
- Vollständige Löschung von Benutzerkonten
- Koordination der Bereitstellung des Startkapitals und der Erstellung des ersten historischen Portfolioeintrags bei der Registrierung

**Attribute**

| Attribut | Datentyp | Beschreibung |
|---|---|---|
| db | Session | SQLAlchemy-Datenbanksitzung für den Zugriff auf die Datenbank |
| bank_service | BankService | Service zur Bereitstellung des virtuellen Startkapitals |
| portfolio_service | PortfolioService | Service zur Erstellung des ersten historischen Portfolioeintrags |
| secret_key | str | Geheimer Schlüssel zur Signierung und Überprüfung von JWTs |
| token_algorithm | str | Verwendeter Algorithmus zur Signierung der JWTs |
| token_expire_minutes | int | Gültigkeitsdauer eines JWT in Minuten |


**Öffentliche Methoden**

| Methode | Übergabeparameter | Rückgabewert | Beschreibung |
|---|---|---|---|
| register_user() | full_name: str, birth_date: date, username: str, password: str, password_confirmation: str | str | Validiert die Benutzerdaten, erstellt ein Benutzerkonto mit Startkapital und initialem Portfolioeintrag sowie eine Benutzersitzung und gibt das JWT zurück. |
| login_user() | username: str, password: str | str | Überprüft die Zugangsdaten, erstellt eine neue Benutzersitzung und gibt das JWT zurück. |
| logout_user() | access_token: str | None | Beendet die aktuelle Benutzersitzung und macht das zugehörige JWT ungültig. |
| delete_user() | user_id: int, password: str | None | Überprüft das Passwort und löscht das Benutzerkonto einschließlich aller zugehörigen Daten. |
| get_user() | user_id: int | User | Ruft das zugehörige Benutzerobjekt zur internen Verarbeitung ab. |
| update_full_name() | user_id: int, full_name: str | User | Validiert und aktualisiert den vollständigen Namen des Benutzers. |
| change_password() | user_id: int, current_password: str, new_password: str, password_confirmation: str, current_session_id: str | None | Überprüft das bisherige und das neue Passwort, aktualisiert den Passwort-Hash und beendet alle anderen Benutzersitzungen. |
| get_current_user() | access_token: str | User | Überprüft das JWT und die zugehörige Benutzersitzung und ermittelt den authentifizierten Benutzer. |


**Interne Methoden**

| Methode | Übergabeparameter | Rückgabewert | Beschreibung |
|---|---|---|---|
| _validate_full_name() | full_name: str | None | Überprüft den vollständigen Namen anhand der festgelegten Anforderungen. |
| _validate_birth_date() | birth_date: date | None | Überprüft die Gültigkeit des Geburtsdatums. |
| _validate_username() | username: str | None | Überprüft das Format und die Eindeutigkeit des Benutzernamens. |
| _validate_password() | password: str | None | Überprüft die festgelegten Passwortanforderungen. |
| _hash_password() | password: str | str | Erstellt mithilfe von bcrypt einen sicheren Passwort-Hash. |
| _verify_password() | password: str, password_hash: str | bool | Überprüft, ob das eingegebene Passwort mit dem gespeicherten Passwort-Hash übereinstimmt. |
| _create_session() | user_id: int | UserSession | Erstellt eine neue Benutzersitzung. |
| _create_access_token() | session: UserSession | str | Erstellt ein JWT für die zugehörige Benutzersitzung. |
| _verify_access_token() | access_token: str | UserSession | Überprüft die Signatur und Gültigkeitsdauer des JWT sowie das Vorhandensein und die Gültigkeit der zugehörigen Benutzersitzung. |
| _delete_other_sessions() | user_id: int, current_session_id: str | None | Löscht alle Benutzersitzungen mit Ausnahme der aktuellen Sitzung. |

**Besonderheiten**

- Die Validierung der Benutzereingaben erfolgt anhand der in der Anforderungsanalyse festgelegten Anforderungen.
- Die Eindeutigkeit des Benutzernamens wird unabhängig von der Groß- und Kleinschreibung überprüft.
- Passwörter werden ausschließlich in Form eines sicheren Passwort-Hashes gespeichert.
- Bei der Registrierung wird über den BankService ein virtuelles Startkapital von 13.000 € bereitgestellt.
- Über den PortfolioService wird bei der Registrierung ein erster historischer Portfolioeintrag mit einem Portfoliowert von 0 € erstellt.
- Nach erfolgreicher Registrierung wird der Benutzer automatisch angemeldet.
- Bei jeder neuen Anmeldung müssen der Benutzername und das Passwort eingegeben werden.
- Die Gültigkeitsdauer eines JWT beträgt 60 Minuten.
- Eine automatische Verlängerung des JWT oder eine dauerhafte Anmeldung ist nicht vorgesehen.
- Die Benutzersitzungen werden über das technische Datenmodell UserSession verwaltet.
- Das JWT wird im Frontend vorübergehend im sessionStorage gespeichert.
- Nach dem Schließen der Anwendung ist eine erneute Anmeldung vorgesehen. Technische Einschränkungen bei der Wiederherstellung von Browsersitzungen müssen berücksichtigt werden.
- Bei der Abmeldung wird die aktuelle Benutzersitzung gelöscht und das JWT aus dem Frontend entfernt.
- Nach einer erfolgreichen Passwortänderung bleibt die aktuelle Benutzersitzung bestehen. Alle anderen Sitzungen des Benutzers werden gelöscht.
- Bei der Löschung eines Benutzerkontos werden sämtliche benutzerbezogenen Daten einschließlich aller Benutzersitzungen gelöscht.
- Allgemeine Aktieninformationen und historische Aktienkurse bleiben bei einer Kontolöschung unverändert erhalten.
- Bei jeder geschützten Anfrage wird die Identität des Benutzers überprüft.
- Die Benutzer-ID und die aktuelle Sitzungs-ID werden aus der überprüften Authentifizierung ermittelt und nicht ungeprüft vom Frontend übernommen.
- Vollständige User-Objekte dienen ausschließlich der internen Verarbeitung im Backend. Sensible Informationen wie der Passwort-Hash werden nicht an das Frontend übermittelt.
- Der geheime Schlüssel zur Signierung der JWTs darf nicht öffentlich zugänglich sein.
- Zusammengehörige Datenbankänderungen werden innerhalb einer gemeinsamen Datenbanktransaktion durchgeführt.
- Bei Fehlern werden Exceptions ausgelöst, die in verständliche Fehlermeldungen für das Frontend umgewandelt werden.

- Der UserService erhält die Datenbanksitzung
  und den geheimen JWT-Schlüssel über seinen
  Konstruktor.
- BankService und PortfolioService verwenden
  dieselbe Datenbanksitzung.
- Der geheime JWT-Schlüssel wird nicht direkt
  im Quellcode gespeichert.
- Der Schlüssel soll später über eine
  Umgebungsvariable bereitgestellt werden.
- Für HS256 wird ein zufällig erzeugter
  Schlüssel mit mindestens 256 Bit Entropie
  verwendet.
- Benutzernamen bestehen aus ASCII-Buchstaben,
  Zahlen, Unterstrichen und Bindestrichen.
- Die Eindeutigkeit wird mittels NOCASE geprüft.
- Das Geburtsdatum wird anhand des aktuellen
  Datums in der Zeitzone Europe/Berlin geprüft.
- Passwörter werden mithilfe von bcrypt und
  einem zufälligen Salt gehasht.
- Der bcrypt-Kostenfaktor beträgt 12.
- Aufgrund der technischen Begrenzung von bcrypt
  dürfen Passwörter maximal 72 UTF-8-Bytes
  enthalten.
- Passwörter werden vor dem Hashing nicht
  gekürzt oder von Leerzeichen bereinigt.

- Sitzungs-IDs werden mithilfe der Python-Bibliothek
  secrets kryptografisch zufällig erzeugt.
- Das JWT enthält die Benutzer-ID (sub),
  die Sitzungs-ID (sid), den Erstellungszeitpunkt
  (iat) und den Ablaufzeitpunkt (exp).
- Zeitstempel innerhalb des JWT werden als
  Unix-Zeitstempel gespeichert.
- Zeitstempel der Benutzersitzungen werden
  in UTC in der Datenbank gespeichert.
- Bei der Authentifizierung werden die Signatur,
  die Token-Daten, die Gültigkeitsdauer und
  die zugehörige Benutzersitzung überprüft.
- Benutzer-ID und Zeitstempel des JWT müssen
  mit der gespeicherten Sitzung übereinstimmen.
- Jede erfolgreiche Anmeldung erzeugt eine
  neue unabhängige Benutzersitzung.
- Beim Logout wird ausschließlich die aktuelle
  Benutzersitzung gelöscht.
- Bei unbekanntem Benutzernamen und falschem
  Passwort wird dieselbe Fehlermeldung ausgegeben.
- Registrierung und Anmeldung verwenden Savepoints
  für zusammengehörige Datenbankänderungen.
- Die endgültige Bestätigung der Transaktion
  erfolgt durch die aufrufende API.
- JWTs enthalten keine Passwörter oder
  Passwort-Hashes.

- Bei der Änderung des vollständigen Namens
  werden führende und abschließende Leerzeichen
  entfernt.
- Benutzername und Geburtsdatum bleiben
  unveränderlich.
- Vor einer Passwortänderung werden das bisherige
  Passwort, das neue Passwort und dessen
  Bestätigung überprüft.
- Zusätzlich wird überprüft, ob die aktuelle
  Benutzersitzung existiert, gültig ist und
  dem entsprechenden Benutzer gehört.
- Die Aktualisierung des Passwort-Hashes und
  das Löschen der anderen Benutzersitzungen
  erfolgen innerhalb eines gemeinsamen Savepoints.
- Die aktuelle Benutzersitzung bleibt nach
  einer erfolgreichen Passwortänderung bestehen.
- Andere Sitzungen desselben Benutzers werden
  gelöscht.
- Vor einer Kontolöschung muss das aktuelle
  Passwort erfolgreich überprüft werden.
- Die Löschung abhängiger Benutzerdaten erfolgt
  mithilfe der Fremdschlüsselbeziehungen
  mit ON DELETE CASCADE.
- Allgemeine Aktieninformationen und historische
  Aktienkurse bleiben erhalten.
- Nach einer Kontolöschung werden vorhandene
  ORM-Objekte als nicht mehr aktuell markiert.
- Die endgültige Bestätigung der Änderungen
  erfolgt durch die aufrufende API.



#### 3.3.2 StockService

Der StockService übernimmt den Abruf, die Verwaltung und die Verarbeitung der allgemeinen Aktien- und Dividendeninformationen. Die bereitgestellten Informationen werden zentral gespeichert und stehen allen Benutzern zur Verfügung.

**Verantwortlichkeiten**

- Abruf der Aktien- und Dividendeninformationen von TraderFox
- Aktualisierung der Aktienkurse und Dividendeninformationen
- Validierung der extern abgerufenen Daten
- Speicherung und Aktualisierung der Aktieninformationen in der Datenbank
- Bereitstellung der gespeicherten Aktieninformationen
- Speicherung und Abfrage historischer Aktienkurse
- Berechnung der Kursveränderung in Euro und Prozent
- Berechnung der Dividendenrendite
- Berechnung der prozentualen historischen Kursentwicklung
- Erneuter Abruf des aktuellen Aktienkurses vor einem Aktienkauf oder -verkauf
- Erkennung und Behandlung fehlgeschlagener Datenabrufe

**Attribute**

| Attribut | Datentyp | Beschreibung |
|---|---|---|
| db | Session | SQLAlchemy-Datenbanksitzung für den Zugriff auf die Datenbank |
| source_url | str | URL der externen Datenquelle TraderFox |
| request_timeout | int | Maximale Wartezeit für einen externen Datenabruf in Sekunden |

**Öffentliche Methoden**

| Methode | Übergabeparameter | Rückgabewert | Beschreibung |
|---|---|---|---|
| update_stock_data() | – | None | Ruft die Aktien- und Dividendeninformationen ab, validiert diese und erstellt oder aktualisiert die entsprechenden Datenbankeinträge. |
| get_all_stocks() | – | list[Stock] | Gibt die gespeicherten Aktieninformationen für die Aktienübersicht zurück. |
| get_stock() | stock_id: int | Stock | Ruft die gespeicherten Informationen einer bestimmten Aktie ab. |
| refresh_stock_price() | stock_id: int | Decimal | Ruft den aktuellen Kurs einer bestimmten Aktie erneut ab und aktualisiert den gespeicherten Aktienkurs. |
| save_stock_price_history() | scheduled_at: datetime | None | Speichert die historischen Aktienkurse zum vorgesehenen Speicherzeitpunkt und verhindert doppelte Einträge. |
| get_stock_price_history() | stock_id: int, start_date: datetime, end_date: datetime | list[StockPriceHistory] | Gibt die historischen Aktienkurse einer Aktie innerhalb des ausgewählten Zeitraums chronologisch zurück. |
| calculate_price_change() | stock_id: int | Decimal \| None | Berechnet die Differenz zwischen dem aktuellen Aktienkurs und dem vorherigen Schlusskurs in Euro. |
| calculate_price_change_percentage() | stock_id: int | Decimal \| None | Berechnet die prozentuale Kursveränderung gegenüber dem vorherigen Schlusskurs. |
| calculate_dividend_yield() | stock_id: int | Decimal \| None | Berechnet die aktuelle Dividendenrendite anhand der jährlichen Dividende je Aktie und des aktuellen Aktienkurses. |
| calculate_historical_performance() | stock_id: int, start_date: datetime, end_date: datetime | list[tuple[datetime, Decimal]] | Berechnet die prozentuale historische Kursentwicklung innerhalb des ausgewählten Zeitraums. |
| is_stock_data_current() | stock_id: int | bool | Überprüft, ob gültige und ausreichend aktuelle Kursdaten für eine Aktie vorliegen. |

**Interne Methoden**

| Methode | Übergabeparameter | Rückgabewert | Beschreibung |
|---|---|---|---|
| _fetch_stock_data() | – | list[dict] | Ruft die Aktien- und Dividendeninformationen von TraderFox ab. |
| _fetch_stock_price() | ticker: str | Decimal | Ruft den aktuellen Aktienkurs einer bestimmten Aktie anhand ihres Aktienkürzels ab. |
| _parse_stock_data() | raw_data: dict | dict | Wandelt die extern abgerufenen Informationen in ein einheitliches Datenformat um. |
| _validate_stock_data() | stock_data: dict | None | Überprüft die Gültigkeit der aufbereiteten Aktieninformationen. |
| _save_stock_data() | stock_data: dict | Stock | Erstellt oder aktualisiert den zugehörigen Datenbankeintrag. |
| _history_entry_exists() | stock_id: int, scheduled_at: datetime | bool | Überprüft, ob für eine Aktie bereits ein historischer Kurseintrag zum vorgesehenen Speicherzeitpunkt vorhanden ist. |
| _create_history_entry() | stock: Stock, scheduled_at: datetime | StockPriceHistory | Erstellt einen historischen Kurseintrag mit dem tatsächlichen Erfassungszeitpunkt und dem vorgesehenen Speicherzeitpunkt. |

**Besonderheiten**

- TraderFox wird als einzige externe Datenquelle verwendet.
- Der Abruf der Aktien- und Dividendeninformationen erfolgt zentral und unabhängig von den einzelnen Benutzern.
- Beim Start des Backends werden die Aktien- und Dividendeninformationen abgerufen.
- Die Aktienkurse und Dividendeninformationen werden anschließend alle 20 Sekunden aktualisiert.
- Die zeitliche Steuerung der automatischen Aktualisierung und der historischen Speicherung erfolgt über einen separaten Scheduler.
- Beim erstmaligen Abruf werden neue Aktieninformationen in der Datenbank angelegt. Bei späteren Aktualisierungen werden die bestehenden Einträge aktualisiert.
- Bei einem fehlgeschlagenen Datenabruf bleiben die zuletzt erfolgreich abgerufenen Informationen erhalten.
- Der Erfolg des letzten Kursabrufs wird für jede Aktie einzeln über das Attribut price_update_successful erfasst.
- Bei einem teilweise fehlgeschlagenen Datenabruf werden erfolgreich abgerufene Aktieninformationen weiterhin aktualisiert.
- Aktienkäufe und -verkäufe bleiben für Aktien mit gültigen und ausreichend aktuellen Kursdaten möglich.
- Für Aktien mit fehlgeschlagenem Kursabruf werden Aktienkäufe und -verkäufe deaktiviert.
- Bei einem vollständigen Ausfall der externen Datenquelle werden sämtliche Aktienkäufe und -verkäufe deaktiviert.
- Vor der endgültigen Durchführung eines Aktienkaufs oder -verkaufs wird der aktuelle Aktienkurs der betreffenden Aktie erneut abgerufen.
- Historische Aktienkurse werden an Handelstagen um 09:00 Uhr und 17:30 Uhr gespeichert.
- Historische Kurseinträge werden ausschließlich auf Grundlage erfolgreich aktualisierter Aktienkurse erstellt.
- Bei einem verpassten Speicherzeitpunkt gelten die für das Datenmodell StockPriceHistory festgelegten Regeln.
- Doppelte historische Kurseinträge werden anhand der Kombination aus stock_id und scheduled_at verhindert.
- Für die prozentuale historische Kursentwicklung wird der erste verfügbare Aktienkurs innerhalb des ausgewählten Zeitraums als Ausgangswert verwendet.
- Die prozentuale historische Kursentwicklung beginnt für jede Aktie bei 0 %.
- Bei einer Änderung des ausgewählten Zeitraums wird der Ausgangswert neu bestimmt.
- Sind keine historischen Aktienkurse innerhalb des ausgewählten Zeitraums vorhanden, wird eine leere Liste zurückgegeben.
- Die berechneten Kursveränderungen und Dividendenrenditen werden nicht separat in der Datenbank gespeichert.
- Rechnerische Zwischenergebnisse werden nicht vorzeitig gerundet.
- Kann eine Kennzahl aufgrund fehlender Daten oder eines ungültigen Ausgangswerts nicht berechnet werden, wird None zurückgegeben.
- Eine tatsächlich nicht vorhandene Dividendenausschüttung wird mit 0 € gespeichert. Unbekannte Dividendeninformationen werden mit None gekennzeichnet.
- Bei einem fehlgeschlagenen Abruf der Dividendeninformationen bleibt der zuletzt erfolgreich abgerufene Wert erhalten.
- Suche und Sortierung der Aktienübersicht erfolgen im Frontend mithilfe von JavaScript.
- Die Berechnung der Aktienkennzahlen erfolgt ausschließlich im Backend.
- Bei Fehlern werden die entsprechenden Exceptions behandelt und verständliche Fehlermeldungen für das Frontend bereitgestellt.

**Technische Umsetzung des externen Datenabrufs**

Als einzige externe Datenquelle wird TraderFox
verwendet. Die Aktieninformationen werden mithilfe der Bibliotheken requests und BeautifulSoup aus den bereitgestellten HTML-Seiten ausgelesen.

Die DAX-Übersicht enthält eine HTML-Tabelle mit
der ID insert-stocks. Die einzelnen Aktien
werden über ihre TraderFox-ID identifiziert.
Die Ticker können aus dem JavaScript-Objekt
stock_update_elements auf den Detailseiten
ausgelesen werden.
Die Aktienkurse sollen alle 20 Sekunden
aktualisiert werden. Die Dividendeninformationen
sollen einmal täglich aktualisiert werden. Da der vorherige Schlusskurs nicht direkt bereitgestellt wird, wird dieser näherungsweise
aus dem aktuellen Aktienkurs und der prozentualen Kursveränderung berechnet.Die regelmäßige automatische Aktualisierung
setzt voraus, dass der Datenabruf technisch
möglich und gemäß den Nutzungsbedingungen
zulässig ist.

Fehlende oder nicht zuverlässig bestimmbare
Dividendeninformationen werden als None
behandelt. Sie dürfen nicht als Dividende
von 0 Euro interpretiert werden.

Die Überprüfung der Kursaktualität erfolgt zunächst anhand des Zeitpunkts des letzten erfolgreichen Datenabrufs und des konfigurierten maximalen Alters der Kursdaten. Die tatsächliche Aktualität des von TraderFox bereitgestellten Börsenkurses kann dadurch noch nicht vollständig garantiert werden. Die absolute und prozentuale Kursveränderung gegenüber dem vorherigen Schlusskurs sind Näherungswerte, da der Schlusskurs aus der bereitgestellten prozentualen Kursveränderung berechnet wird.

#### 3.3.3 BankService

Der BankService übernimmt die Verwaltung des virtuellen Guthabens der Benutzer innerhalb von DividendLife. Er simuliert ein Bankkonto, über das die finanziellen Vorgänge der Aktienkäufe und -verkäufe abgewickelt werden.

**Verantwortlichkeiten**

- Bereitstellung des virtuellen Startkapitals bei der Registrierung
- Abfrage des aktuell verfügbaren Guthabens
- Überprüfung des verfügbaren Guthabens vor einem Aktienkauf
- Abbuchung des Kaufbetrags bei einem Aktienkauf
- Gutschrift des Verkaufserlöses bei einem Aktienverkauf
- Validierung der zu verarbeitenden Geldbeträge
- Verhinderung negativer Kontostände

**Attribute**

| Attribut | Datentyp | Beschreibung |
|---|---|---|
| db | Session | SQLAlchemy-Datenbanksitzung für den Zugriff auf die Benutzerdaten |
| initial_capital | Decimal | In der Konfigurationsdatei festgelegtes virtuelles Startkapital |

**Öffentliche Methoden**

| Methode | Übergabeparameter | Rückgabewert | Beschreibung |
|---|---|---|---|
| initialize_balance() | user_id: int | None | Initialisiert das Startkapital und das verfügbare Guthaben eines neu registrierten Benutzers. |
| get_balance() | user_id: int | Decimal | Gibt das aktuell verfügbare virtuelle Guthaben des Benutzers zurück. |
| has_sufficient_balance() | user_id: int, amount: Decimal | bool | Überprüft, ob ausreichend Guthaben für den benötigten Geldbetrag vorhanden ist. |
| debit_balance() | user_id: int, amount: Decimal | None | Überprüft das verfügbare Guthaben und zieht den entsprechenden Geldbetrag ab. |
| credit_balance() | user_id: int, amount: Decimal | None | Schreibt den entsprechenden Geldbetrag dem virtuellen Guthaben gut. |

**Interne Methoden**

| Methode | Übergabeparameter | Rückgabewert | Beschreibung |
|---|---|---|---|
| _get_user() | user_id: int | User | Ermittelt das zugehörige Benutzerobjekt in der Datenbank. |
| _validate_amount() | amount: Decimal | None | Überprüft, ob ein gültiger positiver Geldbetrag mit maximal zwei Nachkommastellen vorliegt. |
| _mark_price_update_failed() | ticker: str | None | Kennzeichnet eine fehlgeschlagene Kursaktualisierung, ohne die zuletzt erfolgreich gespeicherten Kursinformationen zu verändern. |
| _create_stock_metadata() | raw_stock: dict, details: dict | dict | Validiert und erstellt die Stammdaten einer einzelnen Aktie. |
| _build_stock_metadata() | raw_stocks: list[dict], stock_details: dict | dict | Erstellt eine eindeutige Zuordnung zwischen TraderFox-IDs und Aktienstammdaten für die Konfigurationsdatei. |

**Besonderheiten**

- Das virtuelle Startkapital beträgt 13.000 € und wird in der Konfigurationsdatei config.json festgelegt.
- Bei der Registrierung werden die Attribute starting_capital und cash_balance des Datenmodells User auf das festgelegte Startkapital gesetzt.
- Die Initialisierung des Guthabens erfolgt ausschließlich bei der erstmaligen Erstellung eines Benutzerkontos.
- Das ursprüngliche Startkapital eines Benutzers bleibt unverändert erhalten.
- Eine spätere Änderung des Startkapitals in der Konfigurationsdatei betrifft ausschließlich neu registrierte Benutzer.
- Das verfügbare Guthaben wird im Datenmodell User gespeichert.
- Sämtliche Geldbeträge werden innerhalb des BankService mit dem Datentyp Decimal verarbeitet.
- Abbuchungen und Gutschriften müssen größer als 0 € sein und dürfen maximal zwei Nachkommastellen besitzen.
- Vor jeder Abbuchung wird überprüft, ob ausreichend Guthaben vorhanden ist.
- Ein negativer Kontostand ist nicht zulässig.
- Bei gleichzeitig ausgeführten Transaktionen muss verhindert werden, dass das verfügbare Guthaben mehrfach ausgegeben wird.
- Bei Aktienkäufen und -verkäufen fallen keine zusätzlichen Gebühren an.
- Erwartete Dividendeneinnahmen werden nicht auf das virtuelle Guthaben gutgeschrieben.
- Monatliche Ausgaben werden nicht vom virtuellen Guthaben abgezogen.
- Der BankService wird bei der Registrierung durch den UserService und bei Aktienkäufen und -verkäufen durch den PortfolioService aufgerufen.
- Guthabenänderungen werden innerhalb einer gemeinsamen Datenbanktransaktion mit den weiteren zugehörigen Änderungen durchgeführt.
- Der BankService führt keine eigenständige endgültige Speicherung dieser Datenbanktransaktionen durch.
- Bei einem Fehler bleiben das bisherige Guthaben und die übrigen zugehörigen Daten unverändert.
- Bei ungültigen Beträgen, nicht vorhandenem Benutzerkonto oder unzureichendem Guthaben werden entsprechende Exceptions ausgelöst.
- Kauf- und Verkaufsvorgänge werden innerhalb
  eines Savepoints durchgeführt.
- Fehler innerhalb eines Kauf- oder Verkaufsvorgangs
  führen zur Rücknahme der zugehörigen Änderungen.
- Die endgültige Bestätigung der Datenbanktransaktion
  erfolgt durch die aufrufende API-Komponente.
- Der bestätigte Aktienkurs wird mit dem verfügbaren
  aktuellen Aktienkurs verglichen.
- Bei einer Kursänderung ist eine erneute
  Bestätigung durch den Benutzer erforderlich.
- Der unmittelbare externe Kursabruf und die
  Speicherung der Depotentwicklung werden in
  späteren Implementierungsschritten ergänzt.
- Die historische Depotentwicklung unterscheidet
  zwischen INITIAL-, BUY-, SELL- und DAILY-Einträgen.
- Kauf- und Verkaufsvorgänge speichern den Depotwert
  innerhalb derselben Datenbanktransaktion.
- Ein leeres Depot wird mit einem Wert von 0 Euro
  gespeichert.
- Historische Depotwerte werden ausschließlich
  bei ausreichend aktuellen Aktienkursen gespeichert.
- Fehlende oder veraltete Kurse anderer Depotpositionen
  verhindern den Historieneintrag, jedoch nicht
  grundsätzlich den Kauf oder Verkauf.
- Tägliche Historieneinträge werden pro Benutzer
  und lokalem Kalendertag nur einmal erstellt.
- Die Prüfung des Kalendertages berücksichtigt
  die konfigurierte Zeitzone Europe/Berlin.
- Zeitpunkte werden in UTC gespeichert.
- Die tägliche Verarbeitung aller Benutzer erfolgt
  innerhalb separater Datenbanktransaktionen.
- save_all_portfolio_histories() benötigt eine
  eigene Datenbanksitzung des Schedulers.
- Die historische Depotentwicklung wird
  chronologisch zurückgegeben.

Für die gezielte Aktualisierung einer einzelnen Aktie wird die zugehörige TraderFox-Detailseite verwendet. Die URL der Detailseite wird gemeinsam mit der TraderFox-ID, dem Ticker und der Währung in der Konfigurationsdatei hinterlegt. Vor der Übernahme des Aktienkurses werden das Aktienkürzel, die Währung, der Kurswert und das Alter des bereitgestellten Zeitstempels überprüft. Die Bedeutung des von TraderFox bereitgestellten Zeitstempels muss vor dem produktiven Einsatz abschließend verifiziert werden. Bei einem fehlgeschlagenen Abruf bleiben der zuletzt gespeicherte Kurs und der Aktualisierungszeitpunkt erhalten. Der Aktualisierungsstatus wird auf False gesetzt und der Handelsvorgang darf nicht fortgesetzt werden.

**Technische Umsetzung der Guthabenverwaltung**

Geldbeträge werden innerhalb des BankService mit
dem Datentyp Decimal verarbeitet. Abbuchungen und Gutschriften erfolgen durch direkte
SQLAlchemy-UPDATE-Anweisungen. Bei einer Abbuchung wird innerhalb der UPDATE-Anweisung überprüft, ob das verfügbare Guthaben ausreicht. Dadurch wird verhindert, dass
eine Abbuchung zu einem negativen Guthaben führt.

Der BankService führt kein eigenständiges commit()durch. Die endgültige Speicherung erfolgt im
Rahmen der übergeordneten Datenbanktransaktion.
Geldbeträge müssen positiv, endlich und in ganzen Cent darstellbar sein. Zusätzlich wird der speicherbare SQLite-Wertebereich berücksichtigt.

Die Zuordnung zwischen TraderFox-ID, Ticker und
Währung wird in der Konfigurationsdatei hinterlegt. Dadurch können die regelmäßigen Kursaktualisierungen mit einem Abruf der DAX-Übersicht durchgeführt werden, ohne sämtliche Detailseiten erneut abzurufen. Bei der Verarbeitung mehrerer Aktien werden
Savepoints verwendet, um einzelne fehlgeschlagene Speichervorgänge zurücksetzen zu können.

#### 3.3.4 PortfolioService

Der PortfolioService übernimmt die Verwaltung der individuellen Aktienportfolios, die Durchführung von Aktienkäufen und -verkäufen sowie die Berechnung der Portfoliokennzahlen.

**Verantwortlichkeiten**

- Durchführung von Aktienkäufen und -verkäufen
- Überprüfung der Kauf- und Verkaufsvoraussetzungen
- Berechnung der maximal kaufbaren und verkaufbaren Aktienanzahl
- Verwaltung der einzelnen Kaufpositionen
- Zusammenfassung der Aktienbestände je Unternehmen
- Berechnung der aktuellen Portfoliowerte
- Berechnung realisierter und unrealisierter Gewinne und Verluste
- Speicherung und Abfrage der Transaktionshistorie
- Speicherung und Abfrage historischer Portfoliowerte
- Koordination der Guthabenänderungen über den BankService

**Attribute**

| Attribut | Datentyp | Beschreibung |
|---|---|---|
| db | Session | SQLAlchemy-Datenbanksitzung für den Zugriff auf die Datenbank |
| stock_service | StockService | Abruf der Aktieninformationen und aktuellen Aktienkurse |
| bank_service | BankService | Überprüfung und Änderung des virtuellen Guthabens |

**Öffentliche Methoden**

| Methode | Übergabeparameter | Rückgabewert | Beschreibung |
|---|---|---|---|
| buy_stock() | user_id: int, stock_id: int, quantity: int, confirmed_price: Decimal | Transaction | Führt einen Aktienkauf durch und erstellt eine neue Kaufposition. |
| sell_stock() | user_id: int, position_id: int, quantity: int, confirmed_price: Decimal | Transaction | Verkauft Aktien einer ausgewählten Kaufposition. |
| get_max_buyable_quantity() | user_id: int, stock_id: int | int | Berechnet die maximal kaufbare Aktienanzahl anhand des verfügbaren Guthabens und des aktuellen Aktienkurses. |
| get_max_sellable_quantity() | user_id: int, position_id: int | int | Ermittelt die maximal verkaufbare Aktienanzahl einer Kaufposition. |
| get_portfolio_positions() | user_id: int | list[PortfolioPosition] | Gibt alle aktuell gehaltenen Kaufpositionen eines Benutzers zurück. |
| get_portfolio_overview() | user_id: int | list[dict] | Fasst die Kaufpositionen je Unternehmen einschließlich ihrer Kennzahlen zusammen. |
| calculate_portfolio_value() | user_id: int | Decimal \| None | Berechnet den aktuellen Gesamtwert aller gehaltenen Aktien. |
| calculate_unrealized_profit_loss() | user_id: int | Decimal \| None | Berechnet den gesamten nicht realisierten Gewinn oder Verlust in Euro. |
| calculate_unrealized_profit_loss_percentage() | user_id: int | Decimal \| None | Berechnet den gesamten nicht realisierten Gewinn oder Verlust in Prozent. |
| calculate_realized_profit_loss() | user_id: int, transaction_id: int | Decimal | Berechnet den realisierten Gewinn oder Verlust einer Verkaufstransaktion in Euro. |
| calculate_realized_profit_loss_percentage() | user_id: int, transaction_id: int | Decimal | Berechnet den realisierten Gewinn oder Verlust einer Verkaufstransaktion in Prozent. |
| get_transaction_history() | user_id: int | list[Transaction] | Gibt sämtliche bisherigen Aktienkäufe und -verkäufe eines Benutzers zurück. |
| save_portfolio_history() | user_id: int, recording_type: str | PortfolioHistory \| None | Erstellt einen historischen Portfolioeintrag, sofern die benötigten Kursdaten vorliegen. |
| save_all_portfolio_histories() | – | None | Speichert die täglichen Portfoliowerte aller Benutzer. |
| get_portfolio_history() | user_id: int | list[PortfolioHistory] | Gibt die historischen Portfoliowerte eines Benutzers chronologisch zurück. |
| get_position() | user_id: int, position_id: int | PortfolioPosition | Gibt eine einzelne Kaufposition des angemeldeten Benutzers zurück. |


**Interne Methoden**

| Methode | Übergabeparameter | Rückgabewert | Beschreibung |
|---|---|---|---|
| _validate_quantity() | quantity: int | None | Überprüft, ob eine positive ganze Aktienanzahl vorliegt. |
| _get_position() | user_id: int, position_id: int | PortfolioPosition | Ruft eine Kaufposition des jeweiligen Benutzers ab. |
| _verify_stock_price() | stock_id: int, confirmed_price: Decimal | Decimal | Ruft den aktuellen Aktienkurs ab und vergleicht diesen mit dem zuletzt bestätigten Kurs. |
| _calculate_transaction_amount() | quantity: int, price: Decimal | Decimal | Berechnet den tatsächlich zu buchenden Kaufbetrag oder Verkaufserlös. |
| _create_position() | user_id: int, stock_id: int, quantity: int, price: Decimal | PortfolioPosition | Erstellt eine neue Kaufposition. |
| _reduce_position() | position: PortfolioPosition, quantity: int | None | Reduziert die verbleibende Aktienanzahl einer Kaufposition. |
| _create_transaction() | position_id: int, transaction_type: str, quantity: int, price: Decimal, total_amount: Decimal | Transaction | Erstellt einen Transaktionseintrag. |
| _calculate_position_value() | position: PortfolioPosition | Decimal \| None | Berechnet den aktuellen Wert einer Kaufposition. |
| _calculate_position_cost() | position: PortfolioPosition | Decimal | Berechnet den ursprünglichen Kaufwert der noch gehaltenen Aktien. |
| _daily_history_exists() | user_id: int, recording_date: date | bool | Überprüft, ob für einen Benutzer bereits ein täglicher Portfolioeintrag vorhanden ist. |

**Berechnungsgrundlagen**

| Kennzahl | Berechnung |
|---|---|
| Kaufbetrag | Gekaufte Aktienanzahl × Kaufkurs |
| Verkaufserlös | Verkaufte Aktienanzahl × Verkaufskurs |
| Ursprünglicher Gesamtkaufpreis | Ursprünglich gekaufte Aktienanzahl × ursprünglicher Kaufkurs |
| Einkaufswert | Verbleibende Aktienanzahl × ursprünglicher Kaufkurs |
| Aktueller Positionswert | Verbleibende Aktienanzahl × aktueller Aktienkurs |
| Unrealisierter Gewinn / Verlust | Aktueller Positionswert − Einkaufswert |
| Unrealisierter Gewinn / Verlust (%) | Unrealisierter Gewinn / Verlust ÷ Einkaufswert × 100 |
| Realisierter Gewinn / Verlust | Verkaufserlös − Einkaufswert der verkauften Aktien |
| Realisierter Gewinn / Verlust (%) | Realisierter Gewinn / Verlust ÷ Einkaufswert der verkauften Aktien × 100 |
| Gesamtportfoliowert | Summe aller aktuellen Positionswerte |
| Gesamter unrealisierter Gewinn / Verlust | Gesamtportfoliowert − gesamter Einkaufswert |
| Gesamter unrealisierter Gewinn / Verlust (%) | Gesamter unrealisierter Gewinn / Verlust ÷ gesamter Einkaufswert × 100 |

**Besonderheiten**

- Jeder Aktienkauf erzeugt eine eigenständige Kaufposition.
- Kaufpositionen desselben Unternehmens bleiben getrennt gespeichert und werden für die Portfolioübersicht zusammengefasst.
- Es können ausschließlich positive ganze Aktienanzahlen gekauft oder verkauft werden.
- Vor der endgültigen Durchführung eines Aktienkaufs oder -verkaufs wird der aktuelle Aktienkurs erneut über den StockService abgerufen.
- Hat sich der Aktienkurs gegenüber dem zuletzt bestätigten Kurs verändert, wird die Transaktion nicht durchgeführt. Der Benutzer muss den aktualisierten Kurs erneut bestätigen.
- Schlägt der erneute Kursabruf fehl, wird die Transaktion abgebrochen.
- Vor einem Aktienkauf wird das verfügbare Guthaben über den BankService überprüft.
- Vor einem Aktienverkauf wird überprüft, ob ausreichend Aktien in der ausgewählten Kaufposition vorhanden sind.
- Bei einem Aktienkauf wird der Kaufbetrag über den BankService abgebucht.
- Bei einem Aktienverkauf wird der Verkaufserlös über den BankService gutgeschrieben.
- Teilverkäufe reduzieren ausschließlich die verbleibende Aktienanzahl der ausgewählten Kaufposition.
- Die ursprünglich gekaufte Aktienanzahl, der ursprüngliche Kaufkurs und das Kaufdatum bleiben unverändert.
- Vollständig verkaufte Kaufpositionen bleiben in der Datenbank erhalten, werden jedoch nicht mehr in der aktuellen Portfolioübersicht angezeigt.
- Bei Aktienkäufen und -verkäufen fallen keine zusätzlichen Gebühren an.
- Jeder erfolgreich durchgeführte Aktienkauf und -verkauf wird in der Transaktionshistorie dokumentiert.
- Guthabenänderungen, Bestandsänderungen, Transaktionseinträge und gegebenenfalls historische Portfolioeinträge werden innerhalb einer gemeinsamen Datenbanktransaktion gespeichert.
- Bei einem Fehler werden sämtliche zugehörigen Änderungen rückgängig gemacht.
- Bei gleichzeitig ausgeführten Transaktionen muss verhindert werden, dass Guthaben oder Aktienbestände mehrfach verwendet werden.
- Realisierte und unrealisierte Gewinne und Verluste werden berechnet und nicht separat in der Datenbank gespeichert.
- Realisierte Gewinne und Verluste werden ausschließlich in der Transaktionshistorie und bei der Verkaufsbestätigung angezeigt.
- Die prozentualen Gewinne und Verluste zusammengefasster Aktienbestände werden anhand ihres gesamten Einkaufswerts berechnet und nicht durch die Mittelwertbildung einzelner prozentualer Gewinne und Verluste.
- Bei einem leeren Portfolio betragen der Portfoliowert sowie der unrealisierte Gewinn oder Verlust 0.
- Fehlende Kursdaten werden nicht als Aktienkurs von 0 € interpretiert.
- Bei fehlgeschlagenen Kursaktualisierungen werden für die aktuelle Portfolioübersicht die zuletzt erfolgreich abgerufenen Aktienkurse verwendet und als nicht aktuell gekennzeichnet.
- Historische Portfoliowerte werden bei der Registrierung, täglich um 17:30 Uhr sowie nach erfolgreichen Aktienkäufen und -verkäufen gespeichert.
- Die tägliche Speicherung erfolgt unabhängig davon, ob der Benutzer angemeldet ist.
- Historische Portfolioeinträge werden ausschließlich auf Grundlage gültiger und ausreichend aktueller Aktienkurse erstellt.
- Kann der gesamte Portfoliowert aufgrund fehlender oder nicht aktueller Aktienkurse nicht zuverlässig ermittelt werden, wird kein historischer Portfolioeintrag erstellt.
- Aktienkäufe und -verkäufe mit erfolgreich aktualisierten Kursdaten bleiben in diesem Fall weiterhin möglich.
- Bei einem leeren Portfolio kann unabhängig von den verfügbaren Aktienkursen ein historischer Portfoliowert von 0 € gespeichert werden.
- Doppelte tägliche Portfolioeinträge werden anhand der Benutzer-ID, des Datums und des Erfassungstyps DAILY verhindert.
- Historische Portfoliowerte werden nachträglich nicht verändert.
- Der historische Portfoliowert umfasst ausschließlich den Wert der gehaltenen Aktien und nicht das virtuelle Guthaben.
- Such-, Sortier- und Filterfunktionen der Portfolioübersicht und Transaktionshistorie werden im Frontend umgesetzt.
- Die fachlichen Berechnungen erfolgen ausschließlich im Backend.
- Bei sämtlichen benutzerbezogenen Datenbankabfragen wird die Zugehörigkeit zum jeweiligen Benutzer überprüft.
- Bei ungültigen Eingaben oder nicht erfüllten Transaktionsvoraussetzungen werden entsprechende Exceptions ausgelöst.
- Depotpositionen und Transaktionen werden zunächst innerhalb einer gemeinsamen Datenbanktransaktion erstellt.
- Interne Methoden führen keinen eigenständigen Commit durch.
- Die Reduzierung des Aktienbestands erfolgt durch eine bedingte SQL-Aktualisierung, welche die verfügbare Restmenge gleichzeitig überprüft.
- Die maximal kaufbare Aktienanzahl wird durch ganzzahlige Division von Guthaben und Aktienkurs in Cent berechnet.
- Bei fehlenden oder nicht ausreichend aktuellen Kursinformationen beträgt die maximal kaufbare Aktienanzahl 0.

#### 3.3.5 DividendService

Der DividendService übernimmt die Berechnung der erwarteten Dividendeneinnahmen auf Grundlage der aktuell gehaltenen Aktien sowie die Berechnung des Deckungsgrads der monatlichen Ausgaben.

**Verantwortlichkeiten**

- Berechnung der erwarteten jährlichen Brutto-Dividenden
- Berechnung der Netto-Dividenden unter Berücksichtigung des festgelegten Steuersatzes
- Berechnung der monatlichen, vierteljährlichen und jährlichen Dividendeneinnahmen
- Berechnung der Dividendeneinnahmen je Unternehmen
- Berechnung des Deckungsgrads
- Behandlung fehlender Dividendeninformationen

**Attribute**

| Attribut | Datentyp | Beschreibung |
|---|---|---|
| portfolio_service | PortfolioService | Zugriff auf die aktuell gehaltenen Aktien |
| stock_service | StockService | Zugriff auf die Dividendeninformationen |
| expense_service | ExpenseService | Zugriff auf die monatlichen Gesamtausgaben |
| tax_rate | Decimal | In der Konfigurationsdatei festgelegter Steuersatz |

**Öffentliche Methoden**

| Methode | Übergabeparameter | Rückgabewert | Beschreibung |
|---|---|---|---|
| calculate_annual_gross_dividends() | user_id: int | Decimal \| None | Berechnet die gesamten jährlichen Brutto-Dividenden. |
| calculate_annual_net_dividends() | user_id: int | Decimal \| None | Berechnet die jährlichen Netto-Dividenden nach Abzug der Steuern. |
| calculate_monthly_net_dividends() | user_id: int | Decimal \| None | Berechnet die durchschnittlichen monatlichen Netto-Dividenden. |
| calculate_quarterly_net_dividends() | user_id: int | Decimal \| None | Berechnet die durchschnittlichen vierteljährlichen Netto-Dividenden. |
| get_dividend_overview() | user_id: int, period: str | list[dict] | Gibt die erwarteten Dividendeneinnahmen je Unternehmen einschließlich des Ausschüttungsrhythmus für den ausgewählten Zeitraum zurück. |
| calculate_coverage_ratio() | user_id: int | Decimal \| None | Berechnet den Deckungsgrad der monatlichen Ausgaben. |

**Interne Methoden**

| Methode | Übergabeparameter | Rückgabewert | Beschreibung |
|---|---|---|---|
| _calculate_stock_dividend() | stock_id: int, quantity: int | Decimal \| None | Berechnet die jährlichen Brutto-Dividenden eines Unternehmens. |
| _calculate_net_dividend() | gross_dividend: Decimal | Decimal | Berechnet die Dividende nach Abzug der Steuern. |
| _convert_dividend_period() | annual_dividend: Decimal, period: str | Decimal | Rechnet die jährliche Dividende in den ausgewählten Zeitraum um. |
| _validate_period() | period: str | None | Überprüft, ob ein zulässiger Zeitraum ausgewählt wurde. |

**Berechnungsgrundlagen**

| Kennzahl | Berechnung |
|---|---|
| Jährliche Brutto-Dividenden je Unternehmen | Gehaltene Aktienanzahl × jährliche Dividende je Aktie |
| Jährliche Brutto-Dividenden insgesamt | Summe der Brutto-Dividenden aller gehaltenen Unternehmen |
| Jährliche Netto-Dividenden | Jährliche Brutto-Dividenden × (1 − Steuersatz) |
| Vierteljährliche Netto-Dividenden | Jährliche Netto-Dividenden ÷ 4 |
| Monatliche Netto-Dividenden | Jährliche Netto-Dividenden ÷ 12 |
| Deckungsgrad (%) | Monatliche Netto-Dividenden ÷ monatliche Gesamtausgaben × 100 |

**Besonderheiten**

- Die Dividendenberechnungen basieren ausschließlich auf den aktuell gehaltenen Aktien eines Benutzers.
- Vollständig verkaufte Kaufpositionen werden nicht berücksichtigt.
- Aktienbestände desselben Unternehmens werden für die Dividendenberechnung zusammengefasst.
- Der pauschale Steuersatz beträgt 30 % und wird in der Konfigurationsdatei config.json festgelegt.
- Die zulässigen Werte für den Darstellungszeitraum sind MONTHLY, QUARTERLY und YEARLY.
- Die jährlichen Dividendeneinnahmen werden gleichmäßig auf den ausgewählten Zeitraum verteilt.
- Der tatsächliche Ausschüttungsrhythmus wird angezeigt, beeinflusst jedoch nicht die Berechnung der durchschnittlichen Dividendeneinnahmen.
- Erwartete Dividendeneinnahmen werden nicht auf das virtuelle Guthaben gutgeschrieben.
- Die berechneten Dividendeneinnahmen und der Deckungsgrad werden nicht separat in der Datenbank gespeichert.
- Bei Veränderungen der Aktienbestände, Dividendeninformationen oder monatlichen Ausgaben werden die betroffenen Kennzahlen neu berechnet.
- Sämtliche Berechnungen erfolgen mit dem Datentyp Decimal.
- Rechnerische Zwischenergebnisse werden nicht vorzeitig gerundet.
- Bei einem leeren Portfolio betragen die erwarteten Dividendeneinnahmen 0 €.
- Bei Aktien ohne Dividendenausschüttung wird eine Dividende von 0 € berücksichtigt.
- Unbekannte Dividendeninformationen werden nicht als Dividende von 0 € interpretiert.
- Sind ältere Dividendeninformationen vorhanden, werden diese weiterhin verwendet und entsprechend gekennzeichnet.
- Fehlen für mindestens eine gehaltene Aktie sämtliche Dividendeninformationen, können die gesamten erwarteten Dividendeneinnahmen und der Deckungsgrad nicht berechnet werden. In diesem Fall wird None zurückgegeben.
- Die bekannten Dividendeneinnahmen einzelner Unternehmen werden weiterhin angezeigt.
- Bei fehlenden monatlichen Ausgaben oder monatlichen Gesamtausgaben von 0 € wird für den Deckungsgrad None zurückgegeben.
- Sind monatliche Ausgaben vorhanden, aber keine Dividendeneinnahmen zu erwarten, beträgt der Deckungsgrad 0 %.
- Der Deckungsgrad kann über 100 % liegen.
- Der DividendService benötigt keine eigene Datenbanksitzung, da sämtliche benötigten Daten über die zugehörigen Serviceklassen bereitgestellt werden.

- Der DividendService erhält den PortfolioService,
  StockService und ExpenseService über seinen
  Konstruktor.
- Der konfigurierte Steuersatz muss zwischen
  0 und 1 liegen.
- Die Dividendenübersicht wird alphabetisch
  nach Unternehmensnamen sortiert.
- Die Dividendenübersicht enthält die jährlichen
  Brutto- und Nettodividenden sowie die Brutto-
  und Nettodividenden des ausgewählten Zeitraums.
- Zusätzlich werden der Aktualisierungszeitpunkt
  und der Aktualitätsstatus der Dividendeninformationen
  zurückgegeben.
- Vorläufig werden Dividendeninformationen als
  aktuell betrachtet, wenn sie am aktuellen
  Kalendertag in der Zeitzone Europe/Berlin
  aktualisiert wurden.
- Die Aktualitätsregel wird bei der Implementierung
  der täglichen Dividendenaktualisierung überprüft.


#### 3.3.6 ExpenseService

Der ExpenseService übernimmt die Verwaltung der individuellen monatlichen Ausgaben eines Benutzers sowie die Berechnung der monatlichen Gesamtausgaben.

**Verantwortlichkeiten**

- Hinzufügen monatlicher Ausgaben
- Bearbeiten bestehender Ausgaben
- Löschen bestehender Ausgaben
- Abfrage aller Ausgaben eines Benutzers
- Berechnung der monatlichen Gesamtausgaben
- Validierung der Ausgabenbezeichnungen und Ausgabenbeträge
- Überprüfung der Eindeutigkeit von Ausgabenbezeichnungen

**Attribute**

| Attribut | Datentyp | Beschreibung |
|---|---|---|
| db | Session | SQLAlchemy-Datenbanksitzung für den Zugriff auf die gespeicherten Ausgaben |

**Öffentliche Methoden**

| Methode | Übergabeparameter | Rückgabewert | Beschreibung |
|---|---|---|---|
| add_expense() | user_id: int, expense_name: str, monthly_amount: Decimal | Expense | Erstellt eine neue monatliche Ausgabe. |
| update_expense() | user_id: int, expense_id: int, expense_name: str, monthly_amount: Decimal | Expense | Bearbeitet eine bestehende monatliche Ausgabe. |
| delete_expense() | user_id: int, expense_id: int | None | Löscht eine bestehende monatliche Ausgabe. |
| get_expenses() | user_id: int | list[Expense] | Gibt alle monatlichen Ausgaben eines Benutzers zurück. |
| calculate_total_monthly_expenses() | user_id: int | Decimal | Berechnet die Summe aller monatlichen Ausgaben. |

**Interne Methoden**

| Methode | Übergabeparameter | Rückgabewert | Beschreibung |
|---|---|---|---|
| _get_expense() | user_id: int, expense_id: int | Expense | Ruft eine bestimmte Ausgabe des jeweiligen Benutzers ab. |
| _validate_expense_name() | expense_name: str | None | Überprüft die Gültigkeit der Ausgabenbezeichnung. |
| _validate_expense_amount() | monthly_amount: Decimal | None | Überprüft die Gültigkeit des Ausgabenbetrags. |
| _expense_name_exists() | user_id: int, expense_name: str, exclude_expense_id: int \| None | bool | Überprüft, ob eine Ausgabenbezeichnung bereits vergeben wurde. Beim Bearbeiten wird die aktuelle Ausgabe von der Überprüfung ausgeschlossen. |

**Besonderheiten**

- Es werden ausschließlich regelmäßige monatliche Ausgaben berücksichtigt.
- Leerzeichen am Anfang und Ende einer Ausgabenbezeichnung werden vor der Validierung und Speicherung automatisch entfernt.
- Ausgabenbezeichnungen müssen anschließend aus mindestens 1 und maximal 100 Zeichen bestehen.
- Buchstaben einschließlich Umlauten, Zahlen und Leerzeichen sind erlaubt.
- Ausgabenbezeichnungen dürfen nicht leer sein oder ausschließlich aus Leerzeichen bestehen.
- Jede Ausgabenbezeichnung darf pro Benutzer nur einmal vorkommen.
    - Bei der Überprüfung der Eindeutigkeit wird zwischen Groß- und Kleinschreibung unterschieden.
- Ausgabenbeträge müssen größer als 0 € sein und dürfen maximal zwei Nachkommastellen besitzen.
- Geldbeträge werden mit dem Datentyp Decimal verarbeitet.
- Änderungen werden unmittelbar in der Datenbank gespeichert.
- Gelöschte Ausgaben werden vollständig aus der Datenbank entfernt.
- Die monatlichen Gesamtausgaben werden durch die Addition aller monatlichen Ausgaben berechnet und nicht separat gespeichert.
- Sind keine Ausgaben vorhanden, betragen die monatlichen Gesamtausgaben 0 €.
- Änderungen an den monatlichen Ausgaben beeinflussen die Berechnung des aktuellen Deckungsgrads.
- Bereits gespeicherte historische Daten werden durch Änderungen nicht beeinflusst.
- Monatliche Ausgaben werden nicht vom virtuellen Guthaben abgezogen.
- Der DividendService greift für die Berechnung des Deckungsgrads auf die monatlichen Gesamtausgaben zu.
- Bei sämtlichen Datenbankabfragen wird die Zugehörigkeit zum jeweiligen Benutzer überprüft.
- Bei ungültigen Eingaben, bereits vergebenen Ausgabenbezeichnungen oder nicht vorhandenen Ausgaben werden entsprechende Exceptions ausgelöst.
- Bei fehlgeschlagenen Änderungen bleiben die bisherigen Daten unverändert.
- Ausgaben werden bei der Abfrage alphabetisch
  nach ihrer Bezeichnung sortiert.
- Ausgabenbeträge werden zusätzlich auf den
  technisch speicherbaren Wertebereich geprüft.
- Änderungen werden innerhalb der aktuellen
  Datenbanktransaktion mittels flush() übertragen.
- Die endgültige Bestätigung der Transaktion
  erfolgt durch die aufrufende API.
- Bei einem Fehler können Änderungen durch
  einen Rollback rückgängig gemacht werden.


#### 3.3.7 Klassendiagramm der Serviceklassen

Das Klassendiagramm stellt die wesentlichen Attribute, Methoden und Abhängigkeiten der Serviceklassen dar. 

```mermaid
classDiagram
    direction TB

    class UserService {
        -BankService bank_service
        -PortfolioService portfolio_service

        +register_user() str
        +login_user() str
        +logout_user() None
        +delete_user() None
        +update_full_name() User
        +change_password() None
        +get_current_user() User
    }

    class StockService {
        -str source_url

        +update_stock_data() None
        +get_all_stocks() list~Stock~
        +get_stock() Stock
        +refresh_stock_price() Decimal
        +save_stock_price_history() None
        +get_stock_price_history() list~StockPriceHistory~
        +calculate_dividend_yield() Decimal|None
    }

    class BankService {
        -Decimal initial_capital

        +initialize_balance() None
        +get_balance() Decimal
        +has_sufficient_balance() bool
        +debit_balance() None
        +credit_balance() None
    }

    class PortfolioService {
        -StockService stock_service
        -BankService bank_service

        +buy_stock() Transaction
        +sell_stock() Transaction
        +get_portfolio_overview() list~dict~
        +calculate_portfolio_value() Decimal|None
        +calculate_unrealized_profit_loss() Decimal|None
        +calculate_realized_profit_loss() Decimal
        +get_transaction_history() list~Transaction~
        +save_portfolio_history() PortfolioHistory|None
        +get_portfolio_history() list~PortfolioHistory~
    }

    class DividendService {
        -PortfolioService portfolio_service
        -StockService stock_service
        -ExpenseService expense_service
        -Decimal tax_rate

        +calculate_annual_net_dividends() Decimal|None
        +calculate_monthly_net_dividends() Decimal|None
        +calculate_quarterly_net_dividends() Decimal|None
        +get_dividend_overview() list~dict~
        +calculate_coverage_ratio() Decimal|None
    }

    class ExpenseService {
        +add_expense() Expense
        +update_expense() Expense
        +delete_expense() None
        +get_expenses() list~Expense~
        +calculate_total_monthly_expenses() Decimal
    }

    %% Beziehungen
    UserService --> BankService
    UserService --> PortfolioService
    PortfolioService --> BankService
    PortfolioService --> StockService
    DividendService --> PortfolioService
    DividendService --> StockService
    DividendService --> ExpenseService

    %% Farbgestaltung
    classDef service fill:#e4f1e5,stroke:#65926b,color:#222
    cssClass "UserService,StockService,BankService,PortfolioService,DividendService,ExpenseService" service
```

**Legende:**

- Grün: Serviceklassen des Backends
- +: Öffentliche Methode
- -: Internes Attribut
- Pfeil: Verwendung einer anderen Serviceklasse


### 3.4 Weitere technische Klassen

Neben den fachlichen Datenmodellen und Serviceklassen werden zusätzliche technische Klassen benötigt. Diese übernehmen die Verwaltung von Benutzersitzungen, die automatische Ausführung zeitgesteuerter Aufgaben sowie die Kommunikation und den Datenaustausch zwischen Frontend und Backend.

#### 3.4.1 UserSession

Die Klasse UserSession stellt ein zusätzliches technisches Datenmodell zur Verwaltung der Benutzersitzungen dar. Sie ermöglicht die Überprüfung, ob eine Benutzersitzung weiterhin gültig ist oder bereits beendet wurde.

**Attribute**

| Attribut | Datentyp | Beschreibung |
|---|---|---|
| session_id | str | Eindeutige ID der Benutzersitzung |
| user_id | int | ID des zugehörigen Benutzers |
| created_at | datetime | Erstellungszeitpunkt der Sitzung |
| expires_at | datetime | Ablaufzeitpunkt der Sitzung |

**Besonderheiten**

- Jede erfolgreiche Anmeldung erzeugt eine neue Benutzersitzung.
- Auch bei der automatischen Anmeldung nach einer erfolgreichen Registrierung wird eine Benutzersitzung erstellt.
- Jede Benutzersitzung besitzt eine eindeutige Sitzungs-ID.
- Ein Benutzer kann mehrere Benutzersitzungen besitzen.
- Jede Benutzersitzung ist genau einem Benutzer zugeordnet.
- Eine Benutzersitzung ist ab ihrer Erstellung 60 Minuten gültig.
- Die Gültigkeitsdauer wird durch die Nutzung der Anwendung nicht automatisch verlängert.
- Die Sitzungs-ID wird im zugehörigen JWT-Token hinterlegt.
- Bei geschützten Anfragen wird neben der Gültigkeit des JWT-Tokens auch die zugehörige Benutzersitzung überprüft.
- Beim Logout wird die entsprechende Benutzersitzung gelöscht.
- Bei einer Passwortänderung werden alle anderen Benutzersitzungen des Benutzers gelöscht.
- Beim Löschen eines Benutzerkontos werden sämtliche zugehörigen Benutzersitzungen gelöscht.
- Abgelaufene Benutzersitzungen können nicht mehr verwendet werden.
- Abgelaufene Benutzersitzungen werden regelmäßig durch eine zeitgesteuerte Hintergrundaufgabe aus der Datenbank entfernt.
- Die Verwaltung der Benutzersitzungen erfolgt durch den UserService.
- Das Datenmodell besitzt keine eigenen fachlichen Methoden.


#### 3.4.2 Scheduler

Der Scheduler übernimmt die automatische Ausführung zeitgesteuerter Hintergrundaufgaben innerhalb des Backends. Für die zeitliche Steuerung wird die Bibliothek APScheduler verwendet.

**Verantwortlichkeiten**

- Regelmäßige Aktualisierung der Aktien- und Dividendeninformationen
- Zeitgesteuerte Speicherung historischer Aktienkurse
- Tägliche Speicherung historischer Portfoliowerte
- Nachholen verpasster Speicherzeitpunkte am selben Tag
- Vermeidung mehrfach ausgeführter Hintergrundaufgaben
- Bereinigung abgelaufener Benutzersitzungen

**Attribute**

| Attribut | Datentyp | Beschreibung |
|---|---|---|
| scheduler | BackgroundScheduler | APScheduler-Instanz zur zeitlichen Steuerung der Hintergrundaufgaben |
| session_factory | sessionmaker | Erstellt Datenbanksitzungen für die Hintergrundaufgaben |
| update_interval | int | Aktualisierungsintervall der Aktiendaten in Sekunden |
| stock_history_times | list[str] | Festgelegte Speicherzeitpunkte der historischen Aktienkurse |
| portfolio_history_time | str | Festgelegter Speicherzeitpunkt der historischen Portfoliowerte |
| timezone | str | Zeitzone der zeitgesteuerten Aufgaben |

**Öffentliche Methoden**

| Methode | Übergabeparameter | Rückgabewert | Beschreibung |
|---|---|---|---|
| start() | – | None | Startet den Scheduler und die zeitgesteuerten Hintergrundaufgaben. |
| stop() | – | None | Beendet den Scheduler und die zeitgesteuerten Hintergrundaufgaben. |

**Interne Methoden**

| Methode | Übergabeparameter | Rückgabewert | Beschreibung |
|---|---|---|---|
| _register_jobs() | – | None | Registriert die zeitgesteuerten Hintergrundaufgaben. |
| _update_stock_data() | – | None | Veranlasst die Aktualisierung der Aktienkurse. |
| _save_stock_history() | scheduled_at: datetime \| str | None | Veranlasst die Speicherung historischer Aktienkurse. |
| _save_portfolio_history() | – | None | Veranlasst die Speicherung historischer Portfoliowerte über den PortfolioService. |
| _catch_up_missed_jobs() | – | None | Überprüft beim Backend-Start, ob Speicherzeitpunkte am aktuellen Tag verpasst wurden, und holt diese entsprechend den festgelegten Regeln nach. |
| _cleanup_expired_sessions() | – | None | Entfernt abgelaufene Benutzersitzungen aus der Datenbank. |
| _is_trading_time() | current_time: datetime | bool | Überprüft das vorgesehene Handelszeitfenster. |
| _update_dividend_data() | – | None | Veranlasst die tägliche Dividendenaktualisierung. |
| _resolve_scheduled_at() | scheduled_at: datetime \| str | datetime | Wandelt den geplanten Speicherzeitpunkt in UTC um. |
| _run_stock_history_job() | scheduled_at: str | None | Koordiniert die Aktienkursaktualisierung und die anschließende historische Speicherung. |

**Zeitplanung**


| Hintergrundaufgabe | Ausführungszeitpunkt |
|---|---|
| Aktualisierung der Aktienkurse | Alle 20 Sekunden während der vorgesehenen Handelszeiten |
| Aktualisierung der Dividendeninformationen | Täglich um 18:00 Uhr |
| Speicherung historischer Aktienkurse | An Handelstagen um 09:00 und 17:30 Uhr |
| Speicherung historischer Portfoliowerte | Täglich um 17:30 Uhr |
| Nachholen verpasster Speicherzeitpunkte | Beim Start des Backends |
| Bereinigung abgelaufener Benutzersitzungen | Täglich um 00:00 Uhr |
| dividend_update_time | str | Zeitpunkt der täglichen Dividendenaktualisierung |
| session_cleanup_time | str | Zeitpunkt der Sitzungsbereinigung |
| local_timezone | ZoneInfo | Zeitzonenobjekt für Zeitumrechnungen |
| external_data_updates_enabled | bool | Aktivierung externer Datenabrufe |
| _job_lock | RLock | Verhindert parallele Ausführungen der Hintergrundaufgaben innerhalb einer Scheduler-Instanz |

**Besonderheiten**

- Der Scheduler wird beim Start des Backends gestartet.
- Beim Beenden des Backends wird der Scheduler ordnungsgemäß beendet.
- Die Hintergrundaufgaben werden unabhängig von angemeldeten Benutzern ausgeführt.
- Die zeitliche Steuerung erfolgt anhand der Zeitzone Europe/Berlin.
- Aktualisierungsintervalle und Ausführungszeitpunkte werden in der Konfigurationsdatei config.json hinterlegt.
- Jede Hintergrundaufgabe erhält eine eigene SQLAlchemy-Datenbanksitzung.
- Nach Abschluss einer Hintergrundaufgabe wird die zugehörige Datenbanksitzung geschlossen.
- Der Scheduler führt keine eigenen fachlichen Berechnungen durch, sondern ruft die entsprechenden Servicefunktionen auf.
- Beim Backend-Start werden die Aktien- und Dividendeninformationen aktualisiert, bevor verpasste historische Speicherzeitpunkte nachgeholt werden.
- Bei verpassten Speicherzeitpunkten werden ausschließlich Speicherzeitpunkte des aktuellen Tages berücksichtigt.
- Wurden beide täglichen Speicherzeitpunkte der historischen Aktienkurse verpasst, wird ausschließlich der zuletzt verpasste Speicherzeitpunkt nachgeholt.
- Historische Einträge werden ausschließlich anhand tatsächlich verfügbarer und gültiger Kursdaten erstellt.
- Historische Einträge werden mit dem tatsächlichen Erfassungszeitpunkt gespeichert.
- Bereits vorhandene historische Einträge werden nicht erneut erstellt.
- Die mehrfache gleichzeitige Ausführung derselben Hintergrundaufgabe wird verhindert.
- Die Bereinigung abgelaufener Benutzersitzungen beeinflusst keine weiterhin gültigen Sitzungen.
- Abgelaufene Benutzersitzungen sind unabhängig vom Zeitpunkt ihrer Löschung ungültig.
- Fehler bei der Ausführung von Hintergrundaufgaben werden protokolliert und dürfen nicht zum vollständigen Abbruch des Schedulers führen.
- Der Scheduler verwendet die Klasse BackgroundScheduler
  aus der Bibliothek APScheduler.
- Regelmäßige Aktienkursaktualisierungen werden über
  einen IntervalTrigger eingeplant.
- Aufgaben mit festen Uhrzeiten werden über
  CronTrigger eingeplant.
- Die vorgesehenen Handelszeiten sind Montag bis
  Freitag von 09:00 bis 17:30 Uhr.
- Eine gesonderte Berücksichtigung von Börsenfeiertagen
  ist noch nicht implementiert.
- Jede Hintergrundaufgabe erhält eine eigene
  Datenbanksitzung.
- Ein RLock verhindert parallele Ausführungen
  unterschiedlicher Hintergrundaufgaben innerhalb
  derselben Scheduler-Instanz.
- Die Einstellung max_instances=1 verhindert
  parallele Ausführungen desselben Jobs.
- Verpasste Ausführungen desselben Jobs können
  durch coalesce=True zusammengefasst werden.
- Die zulässige Verspätung eines Jobs beträgt
  60 Sekunden.
- Externe Datenabrufe können über die Einstellung
  external_data_updates_enabled aktiviert oder
  deaktiviert werden.
- Externe Datenabrufe bleiben bis zur abschließenden
  Klärung der Datenbeschaffung deaktiviert.
- Die Methode zur täglichen Dividendenaktualisierung
  ist vorläufig als Platzhalter implementiert.
- Der Scheduler wird über den FastAPI-Lifespan
  gestartet und beendet.
- Beim Backend-Start werden zunächst abgelaufene
  Benutzersitzungen entfernt.
- Anschließend wird die Aktienkursaktualisierung
  unter Berücksichtigung der Konfiguration aufgerufen.
- Verpasste Speicherzeitpunkte werden ausschließlich
  für den aktuellen Tag berücksichtigt.
- Bei mehreren verpassten Aktienkurs-Speicherzeitpunkten
  wird nur der letzte Zeitpunkt berücksichtigt.
- An Werktagen werden die Aktienkursaktualisierung,
  Aktienkurshistorie und Portfoliohistorie zum
  gemeinsamen Speicherzeitpunkt nacheinander ausgeführt.
- Am Wochenende wird die Portfoliohistorie
  separat eingeplant.
- Beim Beenden des Backends wird zunächst der
  Scheduler beendet. Anschließend werden die
  Datenbankverbindungen freigegeben.
- Das Backend wird mit einem einzelnen
  Anwendungsprozess betrieben.

#### 3.4.3 APIClient

Der APIClient übernimmt die zentrale HTTP-Kommunikation zwischen Frontend und Backend. Er befindet sich innerhalb des Frontends und ermöglicht den einheitlichen Aufruf der Backend-Schnittstellen.

**Verantwortlichkeiten**

- Aufbau und Versand von HTTP-Anfragen an das Backend
- Übertragung von Anfrageparametern und JSON-Daten
- Übertragung des JWT-Tokens bei geschützten Anfragen
- Verarbeitung der HTTP-Antworten
- Behandlung von Kommunikationsfehlern
- Bereitstellung der empfangenen Daten für die Frontend-Komponenten

**Attribute**

| Attribut | Datentyp | Beschreibung |
|---|---|---|
| base_url | str | Basisadresse des Backends |
| request_timeout | int | Maximale Wartezeit auf eine Antwort des Backends in Sekunden |

**Öffentliche Methoden**

| Methode | Übergabeparameter | Rückgabewert | Beschreibung |
|---|---|---|---|
| get() | endpoint: str, token: str \| None, params: dict \| None | dict \| list | Ruft Daten über eine GET-Anfrage vom Backend ab. |
| post() | endpoint: str, data: dict, token: str \| None | dict \| None | Übermittelt Daten über eine POST-Anfrage an das Backend. |
| put() | endpoint: str, data: dict, token: str \| None | dict \| None | Übermittelt Änderungen über eine PUT-Anfrage an das Backend. |
| delete() | endpoint: str, token: str \| None, data: dict \| None | None | Veranlasst das Löschen von Daten über eine DELETE-Anfrage. |

**Interne Methoden**

| Methode | Übergabeparameter | Rückgabewert | Beschreibung |
|---|---|---|---|
| _build_headers() | token: str \| None | dict | Erstellt die benötigten HTTP-Header und ergänzt bei geschützten Anfragen den JWT-Token. |
| _handle_response() | response: Response | dict \| list \| None | Überprüft den HTTP-Statuscode und verarbeitet die empfangenen Antwortdaten. |

**Verwendete HTTP-Methoden**

| HTTP-Methode | Verwendung | Beispiel |
|---|---|---|
| GET | Abrufen von Daten | Abrufen der Portfolioübersicht |
| POST | Erstellen von Daten oder Ausführen einer Aktion | Durchführung eines Aktienkaufs |
| PUT | Bearbeiten vorhandener Daten | Änderung einer monatlichen Ausgabe |
| DELETE | Löschen vorhandener Daten | Löschen einer monatlichen Ausgabe |

**Besonderheiten**

- Der APIClient befindet sich ausschließlich im Frontend.
- Die Kommunikation mit dem Backend erfolgt über HTTP.
- Strukturierte Anfrage- und Antwortdaten werden im JSON-Format übertragen.
- Für die HTTP-Kommunikation wird die Python-Bibliothek Requests verwendet.
- Die Basisadresse des Backends und die maximale Wartezeit werden über die Konfigurationsdatei config.json festgelegt.
- Bei geschützten Anfragen wird der JWT-Token im Authorization-Header als Bearer-Token übertragen.
- Der APIClient speichert keine Benutzerdaten oder JWT-Tokens dauerhaft.
- Der benötigte JWT-Token wird bei jeder geschützten Anfrage übergeben.
- Bei automatischen Aktualisierungen kann JavaScript die entsprechenden Frontend-Routen aufrufen, welche anschließend über den APIClient mit dem Backend kommunizieren.
- HTTP-Statuscodes werden ausgewertet und entsprechend verarbeitet.
- Fehlerhafte Anfragen, Zeitüberschreitungen und fehlgeschlagene Verbindungen werden behandelt.
- Bei fehlgeschlagenen Anfragen werden entsprechende Exceptions ausgelöst.
- Der APIClient besitzt keinen direkten Zugriff auf die Datenbank.
- Der APIClient führt keine fachlichen Berechnungen durch.
- Sämtliche fachlichen Berechnungen und die Verarbeitung der gespeicherten Daten erfolgen ausschließlich im Backend.


#### 3.4.4 Pydantic-Modelle

Pydantic-Modelle dienen der Strukturierung und Validierung der zwischen Frontend und Backend übertragenen Daten. Hierfür wird Pydantic in der Version 2 verwendet.

Die Modelle definieren, welche Daten eine API-Schnittstelle entgegennimmt und welche Daten sie zurückgibt. Dabei wird zwischen Anfrage- und Antwortmodellen unterschieden.

**Verantwortlichkeiten**

- Definition der erwarteten Anfragedaten
- Definition der zurückgegebenen Antwortdaten
- Überprüfung der Datentypen
- Überprüfung erforderlicher Eingabefelder
- Validierung der grundlegenden Datenstruktur
- Verhinderung der unbeabsichtigten Übertragung sensibler Daten
- Bereitstellung einer einheitlichen Datenstruktur für die API-Schnittstellen

**Arten von Pydantic-Modellen**

| Modellart | Beschreibung | Beispiel |
|---|---|---|
| Request-Modell | Definiert die Daten, welche das Backend bei einer Anfrage entgegennimmt. | RegisterRequest |
| Response-Modell | Definiert die Daten, welche das Backend als Antwort zurückgibt. | UserResponse |

**Beispiel: RegisterRequest**

| Attribut | Datentyp | Beschreibung |
|---|---|---|
| full_name | str | Vollständiger Name des Benutzers |
| birth_date | date | Geburtsdatum des Benutzers |
| username | str | Gewünschter Benutzername |
| password | str | Gewähltes Passwort |
| password_confirmation | str | Wiederholung des gewählten Passworts |

**Besonderheiten**

- Pydantic-Modelle sind keine Datenbankmodelle.
- Für Pydantic-Modelle werden keine zusätzlichen Datenbanktabellen erstellt.
- Pydantic-Modelle und SQLAlchemy-Datenmodelle werden voneinander getrennt definiert.
- Die Pydantic-Modelle übernehmen die Validierung der grundlegenden Datenstruktur.
- Fachliche Validierungen und Berechnungen erfolgen weiterhin in den zuständigen Serviceklassen.
- Sensible Informationen wie Passwort-Hashes werden nicht in Antwortmodellen bereitgestellt.
- Berechnete Kennzahlen können Bestandteil eines Antwortmodells sein, ohne separat in der Datenbank gespeichert zu werden.
- Die vollständige Definition der benötigten Pydantic-Modelle erfolgt gemeinsam mit der Spezifikation der API-Schnittstellen in Abschnitt 5.


#### 3.4.5 Klassendiagramm der technischen Klassen

Das Klassendiagramm stellt die wesentlichen Attribute, Methoden und Abhängigkeiten der technischen Klassen dar. 

```mermaid
classDiagram
    direction TB

    class Scheduler {
        -int update_interval
        -list~str~ stock_history_times
        -str portfolio_history_time

        +start() None
        +stop() None

        -_update_stock_data() None
        -_save_stock_history() None
        -_save_portfolio_history() None
        -_catch_up_missed_jobs() None
        -_cleanup_expired_sessions() None
    }

    class APIClient {
        -str base_url
        -int request_timeout

        +get() dict|list
        +post() dict|None
        +put() dict|None
        +delete() None
    }

    class StockService
    class PortfolioService
    class UserSession

    %% Abhängigkeiten
    Scheduler ..> StockService
    Scheduler ..> PortfolioService
    Scheduler ..> UserSession

    %% Farbgestaltung
    classDef frontend fill:#dfeafa,stroke:#648bb9,color:#222
    classDef backend fill:#e4f1e5,stroke:#65926b,color:#222
    classDef model fill:#fff0dc,stroke:#c48d46,color:#222

    cssClass "APIClient" frontend
    cssClass "Scheduler,StockService,PortfolioService" backend
    cssClass "UserSession" model
```

**Legende:**

- Blau: Frontend
- Grün: Backend
- Orange: Datenmodell
- +: Öffentliche Methode
- -: Internes Attribut oder interne Methode
- Gestrichelter Pfeil: Abhängigkeit

Der APIClient kommuniziert ausschließlich über HTTP mit der Backend-API.

### 3.5 UML-Klassendiagramm

Das folgende Klassendiagramm stellt die Datenmodelle mit ihren Attributen, Datentypen und Beziehungen dar.

```mermaid
classDiagram
    direction TB

    class User {
        +int user_id
        +str full_name
        +date birth_date
        +str username
        +str password_hash
        +Decimal cash_balance
        +Decimal starting_capital
    }

    class Stock {
        +int stock_id
        +str company_name
        +str ticker
        +Decimal current_price
        +Decimal previous_close
        +Decimal annual_dividend
        +str dividend_frequency
        +datetime last_updated
        +datetime dividend_updated
        +bool price_update_successful
    }

    class PortfolioPosition {
        +int position_id
        +int user_id
        +int stock_id
        +datetime purchase_date
        +int original_quantity
        +int remaining_quantity
        +Decimal purchase_price
    }

    class Transaction {
        +int transaction_id
        +int position_id
        +str transaction_type
        +datetime transaction_date
        +int quantity
        +Decimal transaction_price
        +Decimal total_amount
    }

    class Expense {
        +int expense_id
        +int user_id
        +str expense_name
        +Decimal monthly_amount
    }

    class StockPriceHistory {
        +int history_id
        +int stock_id
        +Decimal price
        +datetime recorded_at
        +datetime scheduled_at
    }

    class PortfolioHistory {
        +int portfolio_history_id
        +int user_id
        +Decimal portfolio_value
        +datetime recorded_at
        +str recording_type
    }

    class UserSession {
        +str session_id
        +int user_id
        +datetime created_at
        +datetime expires_at
    }

    %% Beziehungen
    User "1" -- "0..*" PortfolioPosition
    User "1" -- "0..*" Expense
    User "1" -- "0..*" PortfolioHistory
    User "1" -- "0..*" UserSession

    Stock "1" -- "0..*" PortfolioPosition
    Stock "1" -- "0..*" StockPriceHistory

    PortfolioPosition "1" -- "1..*" Transaction

    %% Farbgestaltung
    classDef model fill:#fff0dc,stroke:#c48d46,color:#222
    cssClass "User,Stock,PortfolioPosition,Transaction,Expense,StockPriceHistory,PortfolioHistory,UserSession" model
```

**Legende:**

- Orange: Datenmodelle
- +: Öffentliches Attribut
- 1: Genau ein Objekt
- 0..*: Kein, ein oder mehrere Objekte
- 1..*: Mindestens ein Objekt

Die möglichen fehlenden Attributwerte (None) und weitere Einschränkungen sind in Kapitel 3.2 und Kapitel 4 beschrieben.


## 4. Datenbankstruktur

Für die persistente Speicherung der Anwendungsdaten wird eine relationale SQLite-Datenbank verwendet. Der Zugriff auf die Datenbank erfolgt über SQLAlchemy innerhalb des Backends.

Die Datenbankstruktur basiert auf den zuvor definierten fachlichen und technischen Datenmodellen. Durch die Verwendung von Primärschlüsseln, Fremdschlüsseln und weiteren Einschränkungen wird die Konsistenz der gespeicherten Daten sichergestellt.

### 4.1 Übersicht der Datenbanktabellen

Die Datenbank besteht aus acht Tabellen.

| Datenmodell | Tabellenname | Beschreibung |
|---|---|---|
| User | users | Speicherung der Benutzerkonten und des virtuellen Guthabens |
| Stock | stocks | Speicherung der aktuellen Aktien- und Dividendeninformationen |
| PortfolioPosition | portfolio_positions | Speicherung der einzelnen Aktienkaufpositionen |
| Transaction | transactions | Speicherung der durchgeführten Aktienkäufe und -verkäufe |
| Expense | expenses | Speicherung der individuellen monatlichen Ausgaben |
| StockPriceHistory | stock_price_history | Speicherung historischer Aktienkurse |
| PortfolioHistory | portfolio_history | Speicherung historischer Portfoliowerte |
| UserSession | user_sessions | Speicherung der Benutzersitzungen |

Die Serviceklassen, der Scheduler, der APIClient und die Pydantic-Modelle benötigen keine eigenen Datenbanktabellen.

### 4.2 Beziehungen zwischen den Tabellen

Die Beziehungen zwischen den Datenbanktabellen werden durch Primär- und Fremdschlüssel hergestellt.

| Übergeordnete Tabelle | Untergeordnete Tabelle | Fremdschlüssel | Beziehung | Beschreibung |
|---|---|---|---|---|
| users | user_sessions | user_id | 1:n | Ein Benutzer kann mehrere Benutzersitzungen besitzen |
| users | expenses | user_id | 1:n | Ein Benutzer kann mehrere monatliche Ausgaben besitzen |
| users | portfolio_positions | user_id | 1:n | Ein Benutzer kann mehrere Aktienkaufpositionen besitzen |
| users | portfolio_history | user_id | 1:n | Ein Benutzer kann mehrere historische Portfoliowerte besitzen |
| stocks | portfolio_positions | stock_id | 1:n | Eine Aktie kann Bestandteil mehrerer Aktienkaufpositionen sein |
| stocks | stock_price_history | stock_id | 1:n | Eine Aktie kann mehrere historische Kurseinträge besitzen |
| portfolio_positions | transactions | position_id | 1:n | Eine Aktienkaufposition besitzt genau eine Kauftransaktion und kann mehrere Verkaufstransaktionen besitzen |

Jeder Datensatz einer untergeordneten Tabelle ist genau einem Datensatz der jeweiligen übergeordneten Tabelle zugeordnet.
Zwischen den Tabellen users und stocks besteht eine indirekte n:m-Beziehung, welche über die Tabelle portfolio_positions abgebildet wird.

Die Zuordnung einer Transaktion zu einem Benutzer und einer Aktie erfolgt über die zugehörige Aktienkaufposition. Dadurch müssen die Benutzer-ID und die Aktien-ID nicht zusätzlich in der Tabelle transactions gespeichert werden.


### 4.3 Tabellenstruktur und SQL-Datentypen

Die Datenbanktabellen werden anhand der zuvor definierten Datenmodelle aufgebaut. Die in Python verwendeten Datentypen werden für die Speicherung in geeignete SQLite-Datentypen überführt.

**Verwendete SQLite-Datentypen**

| Datentyp | Verwendung |
|---|---|
| INTEGER | Numerische IDs, Aktienanzahlen, Geldbeträge und Wahrheitswerte |
| TEXT | Zeichenketten, Sitzungs-IDs, Datums- und Zeitangaben |

**Technische Umsetzung der Datentypen mit SQLAlchemy**

Bei der Implementierung werden die SQLAlchemy-Datentypen Integer, Text, Date, DateTime und Boolean verwendet.

Date und DateTime werden in SQLite als DATE beziehungsweise DATETIME deklariert. Die tatsächliche Speicherung der Datums- und Zeitangaben erfolgt als Text.

Boolean wird als BOOLEAN deklariert. Die Speicherung der Wahrheitswerte erfolgt als Integer mit den Werten 0 und 1.

Geldbeträge werden mithilfe des benutzerdefinierten Datentyps MoneyType zwischen Decimal-Werten in Python und ganzzahligen Centbeträgen in SQLite umgewandelt.


**Verwendete Einschränkungen**

| Einschränkung | Beschreibung |
|---|---|
| PRIMARY KEY (PK) | Eindeutige Identifikation eines Datensatzes |
| FOREIGN KEY (FK) | Verweis auf einen Datensatz einer anderen Tabelle |
| NOT NULL | Verpflichtende Angabe eines Wertes |
| UNIQUE | Verhinderung mehrfach vorkommender Werte oder Wertekombinationen |
| CHECK | Überprüfung festgelegter Bedingungen |
| DEFAULT | Festlegung eines Standardwertes |

**Speicherung von Geldbeträgen**

- Sämtliche Geldbeträge werden in der Datenbank als ganze Centbeträge mit dem Datentyp INTEGER gespeichert. Dies gilt ebenfalls für Aktienkurse und Dividenden je Aktie.
- In Python werden Geldbeträge weiterhin mit dem Datentyp Decimal verarbeitet. Beim Speichern und Auslesen erfolgt eine Umrechnung zwischen Euro- und Centbeträgen.
- Aktienkurse und Dividendenbeträge mit mehr als zwei Nachkommastellen werden beim Import kaufmännisch auf zwei Nachkommastellen gerundet.
- Benutzereingaben für monatliche Ausgaben mit mehr als zwei Nachkommastellen werden als ungültig abgelehnt.
- Berechnete Zwischenergebnisse werden nicht vorzeitig gerundet.
- Geldbeträge werden in der Benutzeroberfläche mit zwei Nachkommastellen dargestellt.

**Beispiele für die Speicherung von Geldbeträgen**

| Geldbetrag | Wert in der Datenbank |
|---|---|
| 13.000,00 € | 1300000 |
| 450,50 € | 45050 |
| 123,45 € | 12345 |
| 2,35 € | 235 |

**Speicherung von Datum und Uhrzeit**

- Datums- und Zeitangaben werden im ISO-8601-Format gespeichert.
- Reine Datumsangaben werden im Format YYYY-MM-DD gespeichert.
- Zeitstempel werden einheitlich in UTC gespeichert.
- Die Darstellung der Zeitstempel in der Benutzeroberfläche, sowie zeitgesteuerten Hintergrundaufgaben als auch die Überprüfung täglicher Speicherzeitpunkte erfolgt in der Zeitzone Europe/Berlin.

**Speicherung von Wahrheitswerten**

Wahrheitswerte werden mit dem Datentyp INTEGER gespeichert. Dabei entspricht der Wert 0 dem Wahrheitswert False und der Wert 1 dem Wahrheitswert True.


#### 4.3.1 users

| Attribut | SQLite-Datentyp | Einschränkungen | Besonderheiten |
|---|---|---|---|
| user_id | INTEGER | PK | Wird automatisch vergeben. |
| full_name | TEXT | NOT NULL | Vollständiger Name des Benutzers. |
| birth_date | TEXT | NOT NULL | Wird im Format YYYY-MM-DD gespeichert und kann nachträglich nicht geändert werden. |
| username | TEXT | NOT NULL, UNIQUE | Bei der Überprüfung der Eindeutigkeit wird nicht zwischen Groß- und Kleinschreibung unterschieden. |
| password_hash | TEXT | NOT NULL | Passwörter werden ausschließlich als Passwort-Hash gespeichert. |
| cash_balance | INTEGER | NOT NULL, CHECK >= 0 | Virtuelles Guthaben in Cent. Darf nicht negativ werden. |
| starting_capital | INTEGER | NOT NULL, CHECK > 0 | Startkapital in Cent. Wird bei der Registrierung festgelegt und anschließend nicht mehr verändert. |


#### 4.3.2 stocks

| Attribut | SQLite-Datentyp | Einschränkungen | Besonderheiten |
|---|---|---|---|
| stock_id | INTEGER | PK | Wird automatisch vergeben. |
| company_name | TEXT | NOT NULL | Name des Unternehmens. |
| ticker | TEXT | NOT NULL, UNIQUE | Eindeutiges Aktienkürzel. |
| current_price | INTEGER | CHECK > 0 | Zuletzt erfolgreich abgerufener Aktienkurs in Cent. NULL, wenn noch kein Kurs verfügbar ist. |
| previous_close | INTEGER | CHECK > 0 | Vorheriger Schlusskurs in Cent. NULL, wenn noch kein Schlusskurs verfügbar ist. |
| annual_dividend | INTEGER | CHECK >= 0 | Jährliche Dividende je Aktie in Cent. Eine bekannte Dividende von 0 € wird als 0 gespeichert. Eine unbekannte Dividende wird als NULL gespeichert. |
| dividend_frequency | TEXT | – | Ausschüttungsrhythmus der Dividende. NULL, wenn keine Information verfügbar ist. |
| last_updated | TEXT | – | Zeitpunkt der letzten erfolgreichen Kursaktualisierung. NULL, wenn noch keine erfolgreiche Aktualisierung erfolgt ist. |
| dividend_updated | TEXT | – | Zeitpunkt der letzten erfolgreichen Aktualisierung der Dividendeninformationen. NULL, wenn noch keine erfolgreiche Aktualisierung erfolgt ist. |
| price_update_successful | INTEGER | NOT NULL, DEFAULT 0, CHECK IN (0, 1) | Kennzeichnet, ob der letzte Abruf des Aktienkurses erfolgreich war. |


#### 4.3.3 portfolio_positions

| Attribut | SQLite-Datentyp | Einschränkungen | Besonderheiten |
|---|---|---|---|
| position_id | INTEGER | PK | Wird automatisch vergeben. Jeder Aktienkauf erzeugt eine neue Kaufposition. |
| user_id | INTEGER | FK → users.user_id, NOT NULL | Ordnet die Kaufposition eindeutig einem Benutzer zu. |
| stock_id | INTEGER | FK → stocks.stock_id, NOT NULL | Ordnet die Kaufposition eindeutig einer Aktie zu. |
| purchase_date | TEXT | NOT NULL | Zeitpunkt des Aktienkaufs. Bleibt unverändert. |
| original_quantity | INTEGER | NOT NULL, CHECK > 0 | Ursprünglich gekaufte Aktienanzahl. Bleibt unverändert. |
| remaining_quantity | INTEGER | NOT NULL, CHECK >= 0 | Wird bei einem Aktienverkauf entsprechend reduziert. Vollständig verkaufte Positionen bleiben mit dem Wert 0 gespeichert. |
| purchase_price | INTEGER | NOT NULL, CHECK > 0 | Ursprünglicher Kaufkurs je Aktie in Cent. Bleibt unverändert. |
| Tabellenübergreifende Einschränkung innerhalb der Tabelle | – | CHECK (remaining_quantity <= original_quantity) | Die verbleibende Aktienanzahl darf die ursprünglich gekaufte Aktienanzahl nicht überschreiten. |


#### 4.3.4 transactions

| Attribut | SQLite-Datentyp | Einschränkungen | Besonderheiten |
|---|---|---|---|
| transaction_id | INTEGER | PK | Wird automatisch vergeben. |
| position_id | INTEGER | FK → portfolio_positions.position_id, NOT NULL | Ordnet die Transaktion einer Kaufposition zu. Über diese werden der Benutzer und die Aktie ermittelt. |
| transaction_type | TEXT | NOT NULL, CHECK IN ('BUY', 'SELL') | Kennzeichnet einen Aktienkauf oder Aktienverkauf. |
| transaction_date | TEXT | NOT NULL | Zeitpunkt der Durchführung der Transaktion. |
| quantity | INTEGER | NOT NULL, CHECK > 0 | Anzahl der gekauften oder verkauften Aktien. |
| transaction_price | INTEGER | NOT NULL, CHECK > 0 | Tatsächlich ausgeführter Aktienkurs in Cent. |
| total_amount | INTEGER | NOT NULL, CHECK > 0 | Tatsächlich gebuchter Gesamtbetrag der Transaktion in Cent. |
| Zusätzliche Einschränkung | – | CHECK (total_amount = quantity * transaction_price) | Der Gesamtbetrag muss der gehandelten Aktienanzahl multipliziert mit dem ausgeführten Aktienkurs entsprechen. |
| Gesamter Datensatz | – | – | Durchgeführte Transaktionen werden nach ihrer Erstellung nicht mehr verändert. Realisierte Gewinne und Verluste werden anhand der Transaktionsdaten und des ursprünglichen Kaufkurses berechnet. |


#### 4.3.5 expenses

| Attribut | SQLite-Datentyp | Einschränkungen | Besonderheiten |
|---|---|---|---|
| expense_id | INTEGER | PK | Wird automatisch vergeben. |
| user_id | INTEGER | FK → users.user_id, NOT NULL | Ordnet die Ausgabe eindeutig einem Benutzer zu. |
| expense_name | TEXT | NOT NULL | Leerzeichen am Anfang und Ende werden vor der Speicherung entfernt. Bei der Überprüfung der Eindeutigkeit wird zwischen Groß- und Kleinschreibung unterschieden. |
| monthly_amount | INTEGER | NOT NULL, CHECK > 0 | Monatlicher Ausgabenbetrag in Cent. |
| Zusätzliche Einschränkung | – | UNIQUE (user_id, expense_name) | Jede Ausgabenbezeichnung darf pro Benutzer nur einmal vorkommen. Unterschiedliche Benutzer dürfen identische Ausgabenbezeichnungen verwenden. |
| Gesamter Datensatz | – | – | Nicht mehr benötigte Ausgaben werden vollständig gelöscht. Die monatlichen Gesamtausgaben werden berechnet und nicht separat gespeichert. |


#### 4.3.6 stock_price_history

| Attribut | SQLite-Datentyp | Einschränkungen | Besonderheiten |
|---|---|---|---|
| history_id | INTEGER | PK | Wird automatisch vergeben. |
| stock_id | INTEGER | FK → stocks.stock_id, NOT NULL | Ordnet den historischen Kurseintrag eindeutig einer Aktie zu. |
| price | INTEGER | NOT NULL, CHECK > 0 | Historischer Aktienkurs in Cent. Wird ausschließlich anhand gültiger aktueller Aktienkurse gespeichert. |
| recorded_at | TEXT | NOT NULL | Tatsächlicher Erfassungszeitpunkt des Aktienkurses. |
| scheduled_at | TEXT | NOT NULL | Ursprünglich vorgesehener Speicherzeitpunkt des Aktienkurses. |
| Zusätzliche Einschränkung | – | UNIQUE (stock_id, scheduled_at) | Pro Aktie und vorgesehenem Speicherzeitpunkt darf maximal ein historischer Kurseintrag vorhanden sein. |
| Gesamter Datensatz | – | – | Bereits gespeicherte historische Kurseinträge werden nicht nachträglich verändert. |


#### 4.3.7 portfolio_history

| Attribut | SQLite-Datentyp | Einschränkungen | Besonderheiten |
|---|---|---|---|
| portfolio_history_id | INTEGER | PK | Wird automatisch vergeben. |
| user_id | INTEGER | FK → users.user_id, NOT NULL | Ordnet den historischen Portfoliowert eindeutig einem Benutzer zu. |
| portfolio_value | INTEGER | NOT NULL, CHECK >= 0 | Historischer Portfoliowert in Cent. Das virtuelle Guthaben ist nicht enthalten. Ein leeres Portfolio besitzt einen Wert von 0 €. |
| recorded_at | TEXT | NOT NULL | Tatsächlicher Erfassungszeitpunkt des Portfoliowertes. |
| recording_type | TEXT | NOT NULL, CHECK IN ('INITIAL', 'DAILY', 'BUY', 'SELL') | Kennzeichnet den Anlass der Speicherung: Registrierung, tägliche Speicherung, Aktienkauf oder Aktienverkauf. |
| Zusätzliche Einschränkung | – | Eindeutiger Index für DAILY-Einträge | Pro Benutzer und Kalendertag darf maximal ein DAILY-Eintrag vorhanden sein. Die Bestimmung des Kalendertages erfolgt anhand der Zeitzone Europe/Berlin. Mehrere BUY- und SELL-Einträge am selben Tag sind zulässig. |
| Gesamter Datensatz | – | – | Bei der Registrierung wird ein initialer Portfoliowert von 0 € gespeichert. Weitere Einträge werden täglich sowie nach Aktienkäufen und -verkäufen erstellt, sofern die erforderlichen gültigen Kursdaten vorliegen. Bereits gespeicherte Einträge werden nicht nachträglich verändert. |

Für die Tabelle portfolio_history wird ein
zusammengesetzter Index über user_id und recorded_at erstellt. Dieser unterstützt den chronologischen Abruf historischer Portfoliowerte. Ein partieller eindeutiger Index über user_id und das Datum von recorded_at verhindert mehrere DAILY-Einträge desselben Benutzers am selben Tag.
Einträge der Typen INITIAL, BUY und SELL sind von dieser Eindeutigkeitsbedingung ausgenommen.
Die tägliche Speicherung und das Nachholen verpasster Speicherungen erfolgen zwischen 17:30 Uhr und dem Ende desselben Kalendertages in der Zeitzone Europe/Berlin. Dadurch stimmt das gespeicherte UTC-Datum mit dem lokalen Kalenderdatum überein.

#### 4.3.8 user_sessions

| Attribut | SQLite-Datentyp | Einschränkungen | Besonderheiten |
|---|---|---|---|
| session_id | TEXT | PK, NOT NULL | Wird als zufällig erzeugte eindeutige Zeichenkette vergeben. |
| user_id | INTEGER | FK → users.user_id, NOT NULL | Ordnet die Benutzersitzung eindeutig einem Benutzer zu. Ein Benutzer kann mehrere Sitzungen besitzen. |
| created_at | TEXT | NOT NULL | Erstellungszeitpunkt der Benutzersitzung. |
| expires_at | TEXT | NOT NULL | Ablaufzeitpunkt der Benutzersitzung. Die Gültigkeitsdauer beträgt 60 Minuten. |
| Zusätzliche Einschränkung | – | CHECK (expires_at > created_at) | Der Ablaufzeitpunkt muss nach dem Erstellungszeitpunkt liegen. |
| Gesamter Datensatz | – | – | Beendete und abgelaufene Benutzersitzungen werden aus der Datenbank entfernt. Der vollständige JWT-Token wird nicht gespeichert. |

**Datenbankindizes**

Für die Tabelle user_sessions werden zwei zusätzliche
Datenbankindizes erstellt:

- Ein Index über user_id unterstützt den Abruf aller
  Sitzungen eines Benutzers. Dies ist insbesondere
  bei Passwortänderungen und Kontolöschungen relevant.

- Ein Index über expires_at unterstützt das Auffinden
  abgelaufener Sitzungen bei der automatischen
  Sitzungsbereinigung.

Die session_id ist bereits durch ihre Funktion als
Primärschlüssel eindeutig und indiziert.


### 4.4 Datenintegrität und Löschregeln

Die Datenintegrität wird durch Primärschlüssel, Fremdschlüssel, Eindeutigkeitsbedingungen, weitere Datenbankeinschränkungen und fachliche Validierungen innerhalb der Serviceklassen sichergestellt.

Die Fremdschlüsselüberprüfung wird für sämtliche SQLite-Datenbankverbindungen ausdrücklich aktiviert.

**Löschregeln**

| Löschregel | Beschreibung |
|---|---|
| CASCADE | Zugehörige Datensätze werden beim Löschen des übergeordneten Datensatzes automatisch mitgelöscht. |
| RESTRICT | Das Löschen eines übergeordneten Datensatzes wird verhindert, solange zugehörige Datensätze vorhanden sind. |

**Festgelegte Löschregeln**

| Übergeordnete Tabelle | Untergeordnete Tabelle | Löschregel |
|---|---|---|
| users | user_sessions | CASCADE |
| users | expenses | CASCADE |
| users | portfolio_positions | CASCADE |
| users | portfolio_history | CASCADE |
| portfolio_positions | transactions | CASCADE |
| stocks | portfolio_positions | RESTRICT |
| stocks | stock_price_history | RESTRICT |

**Löschen eines Benutzerkontos**

Beim Löschen eines Benutzerkontos werden sämtliche dem Benutzer zugeordneten Datensätze aus der Datenbank entfernt.

Dazu gehören:

- Benutzerdaten einschließlich des virtuellen Guthabens
- Benutzersitzungen
- Monatliche Ausgaben
- Aktienkaufpositionen
- Transaktionen
- Historische Portfoliowerte

Die allgemeinen Aktieninformationen und historischen Aktienkurse bleiben erhalten, da diese benutzerübergreifend verwendet werden.

Aktieninformationen dürfen nicht gelöscht werden, solange diese mit bestehenden Aktienkaufpositionen oder historischen Kurseinträgen verknüpft sind. Dadurch bleiben bestehende Portfolios und historische Transaktionen weiterhin nachvollziehbar.

**Weitere Maßnahmen zur Sicherstellung der Datenintegrität**

- Die Eindeutigkeit von Benutzernamen und Ausgabenbezeichnungen wird zusätzlich auf Datenbankebene abgesichert.
- Fremdschlüssel dürfen ausschließlich auf vorhandene Datensätze verweisen.
- Die Zugehörigkeit personenbezogener Daten zum jeweiligen Benutzer wird bei sämtlichen geschützten Anfragen überprüft.
- Fachliche Bedingungen, die mehrere Tabellen oder Datensätze betreffen, werden durch die zuständigen Serviceklassen überprüft.
- Zusammengehörige Datenbankänderungen werden innerhalb einer gemeinsamen Datenbanktransaktion durchgeführt.
- Bei fehlgeschlagenen Datenbanktransaktionen werden sämtliche zugehörigen Änderungen rückgängig gemacht.
- Insbesondere Aktienkäufe, Aktienverkäufe, Registrierungen und das Löschen von Benutzerkonten werden atomar durchgeführt.
- Gleichzeitige Datenbankänderungen dürfen nicht zu einem negativen Guthaben oder ungültigen Aktienbeständen führen.

### 4.5 Datenbankdiagramm

Das Datenbankdiagramm stellt sämtliche Datenbanktabellen einschließlich ihrer Attribute, Primärschlüssel, Fremdschlüssel und Beziehungen grafisch dar.
Die Darstellung erfolgt mithilfe eines Entity-Relationship-Diagramms (ER-Diagramm). Das ER-Diagramm stellt die Tabellen der SQLite-Datenbank mit ihren Attributen, Primärschlüsseln, Fremdschlüsseln und Beziehungen dar.

```mermaid
erDiagram
    users ||--o{ portfolio_positions : besitzt
    users ||--o{ expenses : hinterlegt
    users ||--o{ portfolio_history : besitzt
    users ||--o{ user_sessions : besitzt

    stocks ||--o{ portfolio_positions : umfasst
    stocks ||--o{ stock_price_history : besitzt

    portfolio_positions ||--|{ transactions : beinhaltet

    users {
        INTEGER user_id PK
        TEXT full_name
        TEXT birth_date
        TEXT username UK
        TEXT password_hash
        INTEGER cash_balance
        INTEGER starting_capital
    }

    stocks {
        INTEGER stock_id PK
        TEXT company_name
        TEXT ticker UK
        INTEGER current_price
        INTEGER previous_close
        INTEGER annual_dividend
        TEXT dividend_frequency
        TEXT last_updated
        TEXT dividend_updated
        INTEGER price_update_successful
    }

    portfolio_positions {
        INTEGER position_id PK
        INTEGER user_id FK
        INTEGER stock_id FK
        TEXT purchase_date
        INTEGER original_quantity
        INTEGER remaining_quantity
        INTEGER purchase_price
    }

    transactions {
        INTEGER transaction_id PK
        INTEGER position_id FK
        TEXT transaction_type
        TEXT transaction_date
        INTEGER quantity
        INTEGER transaction_price
        INTEGER total_amount
    }

    expenses {
        INTEGER expense_id PK
        INTEGER user_id FK
        TEXT expense_name
        INTEGER monthly_amount
    }

    stock_price_history {
        INTEGER history_id PK
        INTEGER stock_id FK
        INTEGER price
        TEXT recorded_at
        TEXT scheduled_at
    }

    portfolio_history {
        INTEGER portfolio_history_id PK
        INTEGER user_id FK
        INTEGER portfolio_value
        TEXT recorded_at
        TEXT recording_type
    }

    user_sessions {
        TEXT session_id PK
        INTEGER user_id FK
        TEXT created_at
        TEXT expires_at
    }

    %% Farbgestaltung
    classDef database fill:#fff0dc,stroke:#c48d46,color:#222
    class users,stocks,portfolio_positions,transactions,expenses,stock_price_history,portfolio_history,user_sessions database
```

**Legende:**

- PK: Primärschlüssel (Primary Key)
- FK: Fremdschlüssel (Foreign Key)
- UK: Eindeutiger Schlüssel (Unique Key)

Geldbeträge werden als ganzzahlige Centbeträge gespeichert. Datums- und Zeitangaben werden im ISO-Format gespeichert.

Weitere Einschränkungen und zusammengesetzte Eindeutigkeitsbedingungen sind in Kapitel 4.3 beschrieben.


## 5. API-Schnittstellen

Die Kommunikation zwischen Frontend und Backend erfolgt über eine REST-orientierte API. Diese stellt dem Frontend die Funktionen des Backends über definierte Schnittstellen zur Verfügung.

Die API-Endpunkte nehmen Anfragen des Frontends entgegen, überprüfen die übermittelten Daten, rufen die zuständigen Serviceklassen auf und geben die Ergebnisse an das Frontend zurück. Interne Berechnungen und zeitgesteuerte Hintergrundaufgaben werden direkt innerhalb des Backends ausgeführt und benötigen keine eigenen API-Endpunkte.

### 5.1 Allgemeiner Aufbau der API

Die API wird mithilfe von FastAPI innerhalb des Backends bereitgestellt. Die Datenübertragung zwischen Frontend und Backend erfolgt im JSON-Format über HTTP.

| Eigenschaft | Festlegung |
|---|---|
| Basisadresse des Backends | http://127.0.0.1:8000 |
| API-Präfix | /api/v1 |
| Datenformat | JSON |
| Schnittstellenarchitektur | REST-orientierte API |
| Framework | FastAPI |

Durch den gemeinsamen Präfix /api/v1 werden sämtliche API-Endpunkte einer einheitlichen API-Version zugeordnet.

**Verwendete HTTP-Methoden**

| HTTP-Methode | Verwendung |
|---|---|
| GET | Abrufen von Informationen |
| POST | Erstellen neuer Datensätze oder Ausführen von Aktionen |
| PUT | Bearbeiten bestehender Datensätze |
| DELETE | Löschen bestehender Datensätze |

Die API-Endpunkte werden entsprechend ihrer fachlichen Verantwortlichkeiten in verschiedene Funktionsbereiche unterteilt.

Die Validierung der übermittelten Daten und die Definition der zurückgegebenen Datenstrukturen erfolgen mithilfe von Pydantic-Modellen.

**Technische Hilfsendpunkte**

Zusätzlich zu den fachlichen API-Endpunkten stellt das Backend technische Hilfsendpunkte bereit.

| HTTP-Methode | Endpunkt | Beschreibung |
|---|---|---|
| GET | / | Allgemeine Informationen zur Anwendung und ihrem Status |
| GET | /health | Überprüfung der Datenbankverbindung |

Die technischen Hilfsendpunkte benötigen keine
Benutzerauthentifizierung und geben keine
personenbezogenen Daten zurück. FastAPI stellt außerdem automatisch eine interaktive
API-Dokumentation unter /docs und eine alternative Dokumentation unter /redoc bereit.
Die technische API-Dokumentation ermöglicht die
Überprüfung der Backend-Endpunkte unabhängig
vom Frontend.

### 5.2 Authentifizierung und Autorisierung

Die Authentifizierung der API-Anfragen erfolgt mithilfe von JWT-Tokens und den in der Datenbank gespeicherten Benutzersitzungen.

- Die Schnittstellen zur Registrierung und Anmeldung sind ohne JWT-Token erreichbar.
- Alle übrigen fachlichen API-Endpunkte setzen einen gültigen JWT-Token voraus.
- Der JWT-Token wird im Authorization-Header der HTTP-Anfrage als Bearer-Token übermittelt.
- Das Backend überprüft bei jeder geschützten Anfrage die Gültigkeit des Tokens und der zugehörigen Benutzersitzung.
- Die Benutzer-ID wird anhand der überprüften Benutzersitzung ermittelt.
- Eine zusätzliche Übermittlung der Benutzer-ID durch das Frontend ist bei personenbezogenen Anfragen nicht erforderlich.
- Jeder Benutzer darf ausschließlich auf seine eigenen personenbezogenen Daten zugreifen.
- Die Zugehörigkeit angefragter oder zu bearbeitender Datensätze zum angemeldeten Benutzer wird innerhalb des Backends überprüft.

Ungültige, abgelaufene oder nicht mehr vorhandene Benutzersitzungen führen zur Ablehnung der entsprechenden Anfrage.


### 5.3 API-Endpunkte

Die API-Endpunkte werden entsprechend den Funktionsbereichen der Anwendung unterteilt.

Für jeden Endpunkt werden die HTTP-Methode, der relative Endpunktpfad, die benötigten Anfragedaten, das Antwortmodell und die zuständigen Service-Methoden festgelegt.
Sämtliche nachfolgend aufgeführten Endpunktpfade werden um den gemeinsamen API-Präfix /api/v1 ergänzt.

Parameter innerhalb geschweifter Klammern stellen Pfadparameter dar. Weitere Anfrageparameter können als Query-Parameter oder innerhalb des Anfragekörpers übermittelt werden. Die angegebenen Anfrage- und Antwortmodelle werden in Kapitel 5.4 näher beschrieben.


#### 5.3.1 Benutzerverwaltung

| HTTP-Methode | Endpunkt | Anfrage | Antwort | Service-Methode |
|---|---|---|---|---|
| POST | /auth/register | RegisterRequest | TokenResponse | UserService.register_user() |
| POST | /auth/login | LoginRequest | TokenResponse | UserService.login_user() |
| POST | /auth/logout | – | – | UserService.logout_user() |
| GET | /users/me | – | UserResponse | UserService.get_current_user() |
| PUT | /users/me/name | UpdateNameRequest | UserResponse | UserService.update_full_name() |
| PUT | /users/me/password | ChangePasswordRequest | – | UserService.change_password() |
| DELETE | /users/me | DeleteUserRequest | – | UserService.delete_user() |

Der Pfadbestandteil me bezieht sich auf den aktuell angemeldeten Benutzer. Bei der erfolgreichen Registrierung und Anmeldung wird ein JWT-Token zurückgegeben.

**Technische Umsetzung**

- Die Authentifizierungs-Endpunkte werden in
  Backend/api/auth.py implementiert.
- Die Endpunkte der Benutzerverwaltung werden
  in Backend/api/users.py implementiert.
- Gemeinsame API-Abhängigkeiten werden in
  Backend/api/dependencies.py bereitgestellt.
- FastAPI Depends ermöglicht die gemeinsame
  Verwendung von Datenbanksitzungen und Services.
- HTTPBearer liest den JWT-Token aus dem
  Authorization-Header.
- Geschützte Endpunkte ermitteln die Benutzer-ID
  ausschließlich anhand der überprüften Sitzung.
- Die API-Schicht bestätigt erfolgreiche
  schreibende Transaktionen mit commit().
- Bei Fehlern werden nicht bestätigte Änderungen
  mit rollback() zurückgesetzt.
- Die Router werden mit dem gemeinsamen
  Präfix /api/v1 registriert.
- Der geheime JWT-Schlüssel wird bereits
  beim Backend-Start überprüft.
- Validierungsfehlermeldungen werden bereinigt,
  sodass keine übermittelten Passwortwerte
  zurückgegeben werden.
- Die HTTP-Schnittstellen werden mithilfe des
  FastAPI TestClient und httpx überprüft.



#### 5.3.2 Dashboard

| HTTP-Methode | Endpunkt | Anfrage | Antwort | Service-Methode |
|---|---|---|---|---|
| GET | /dashboard | – | DashboardResponse | BankService.get_balance(), PortfolioService.calculate_invested_capital(), PortfolioService.calculate_portfolio_value(), PortfolioService.calculate_unrealized_profit_loss(), PortfolioService.calculate_unrealized_profit_loss_percentage(), PortfolioService.calculate_total_realized_profit_loss(), DividendService.calculate_monthly_net_dividends(), DividendService.calculate_coverage_ratio() |
| GET | /portfolio/history | – | list[PortfolioHistoryResponse] | PortfolioService.get_portfolio_history() |

Die aktuellen Dashboard-Kennzahlen und die historischen Portfoliowerte werden über getrennte Schnittstellen bereitgestellt, da diese unterschiedliche Aktualisierungsintervalle besitzen. Die Zusammenführung der Ergebnisse der verschiedenen Serviceklassen erfolgt innerhalb des Backends.

**Technische Umsetzung**

- Die Dashboard-Endpunkte werden in `Backend/api/dashboard.py` implementiert.
- Die Antwortmodelle werden in `Backend/schemas/dashboard.py` definiert.
- Beide Endpunkte setzen eine gültige Benutzersitzung voraus.
- Die Benutzer-ID wird ausschließlich aus der überprüften Sitzung ermittelt.
- Der Dashboard-Endpunkt führt die Ergebnisse des BankService, PortfolioService, StockService, ExpenseService und DividendService zusammen.
- Das verfügbare Guthaben wird unabhängig vom aktuellen Depotwert dargestellt.
- Die Gewinn- und Verlustberechnung berücksichtigt ausschließlich die aktuell gehaltenen Aktien.
- Der Deckungsgrad wird anhand der erwarteten monatlichen Nettodividenden und der monatlichen Gesamtausgaben berechnet.
- Bei fehlenden Ausgaben oder unbekannten Dividendeneinnahmen wird der Deckungsgrad mit None zurückgegeben.
- Ein Deckungsgrad über 100 Prozent wird nicht begrenzt.
- Die Aktualität der Aktienkurse wird durch stock_data_current dargestellt.
- Die Aktualität der Dividendeninformationen wird durch dividend_data_current dargestellt.
- Bei einem leeren Portfolio gelten beide Aktualitätsattribute als erfüllt.
- Die historischen Portfoliowerte werden chronologisch zurückgegeben.
- Historische Zeitpunkte werden als UTC-Zeit übertragen.
- Die Portfoliohistorie unterscheidet die Speicheranlässe INITIAL, BUY, SELL und DAILY.
- Die Endpunkte verändern keine gespeicherten Daten.


#### 5.3.3 Aktienübersicht

| HTTP-Methode | Endpunkt | Anfrage | Antwort | Service-Methode |
|---|---|---|---|---|
| GET | /stocks | – | list[StockResponse] | StockService.get_all_stocks() |
| GET | /stocks/{stock_id} | stock_id | StockResponse | StockService.get_stock() |
| GET | /stocks/{stock_id}/history | stock_id, start_date, end_date | list[StockHistoryResponse] | StockService.get_stock_price_history(), StockService.calculate_historical_performance() |

Die Aktieninformationen werden um die berechneten absoluten und prozentualen Kursveränderungen sowie die Dividendenrendite ergänzt.

Bei der Abfrage historischer Kursdaten werden der Beginn und das Ende des gewünschten Zeitraums als Query-Parameter übermittelt.

Für die gleichzeitige Darstellung mehrerer Aktien werden die historischen Kursdaten der jeweiligen Aktien separat abgerufen.

Die Suche und Sortierung der Aktien erfolgen innerhalb des Frontends.


**Technische Umsetzung**

- Die Aktienschnittstellen werden in
  Backend/api/stocks.py implementiert.
- Die Antwortmodelle werden in
  Backend/schemas/stocks.py definiert.
- Alle Aktienschnittstellen setzen eine
  gültige Benutzersitzung voraus.
- Die Funktion build_stock_response()
  kombiniert gespeicherte Aktieninformationen
  mit berechneten Kennzahlen des StockService.
- Diese Funktion kann von weiteren
  API-Endpunkten wiederverwendet werden.
- Die Aktieninformationen werden ausschließlich
  aus der lokalen Datenbank gelesen.
- Die API löst keine zusätzlichen externen
  Kursaktualisierungen aus.
- Fehlende Kurs- und Dividendeninformationen
  werden durch None dargestellt.
- Veraltete Aktienkurse bleiben sichtbar,
  werden jedoch als nicht aktuell gekennzeichnet.
- Historische Kurse werden chronologisch
  zurückgegeben.
- Die prozentuale Entwicklung bezieht sich
  auf den ersten verfügbaren Kurs des
  ausgewählten Zeitraums.
- Zeitpunkte werden mit UTC-Zeitzone
  im ISO-8601-Format übertragen.
- Zeitangaben ohne Zeitzone werden
  als UTC interpretiert.
- Decimal-Werte werden als Zeichenketten
  im JSON-Format übertragen.

#### 5.3.4 Portfolio

| HTTP-Methode | Endpunkt | Anfrage | Antwort | Service-Methode |
|---|---|---|---|---|
| GET | /portfolio | – | PortfolioResponse | PortfolioService.get_portfolio_overview() |
| GET | /portfolio/positions | – | list[PortfolioPositionResponse] | PortfolioService.get_portfolio_positions() |
| GET | /portfolio/transactions | – | list[TransactionResponse] | PortfolioService.get_transaction_history() |
| GET | /portfolio/buy/{stock_id} | stock_id | BuyStockInfoResponse | StockService.get_stock(), PortfolioService.get_max_buyable_quantity(), BankService.get_balance() |
| POST | /portfolio/buy | BuyStockRequest | TransactionResponse | PortfolioService.buy_stock() |
| GET | /portfolio/sell/{position_id} | position_id | SellStockInfoResponse | PortfolioService.get_position(), PortfolioService.get_max_sellable_quantity(), StockService.get_stock() |
| POST | /portfolio/sell | SellStockRequest | TransactionResponse | PortfolioService.sell_stock() |

Die Portfolioübersicht enthält die nach Unternehmen zusammengefassten Aktienbestände einschließlich der einzelnen aktiven Kaufpositionen.

Die Transaktionshistorie wird um die zugehörigen Unternehmensinformationen und bei Verkäufen um die berechneten realisierten Gewinne und Verluste ergänzt.

Die Such-, Sortier- und Filterfunktionen werden innerhalb des Frontends umgesetzt.

Bei Aktienkäufen und Aktienverkäufen wird der zuletzt vom Benutzer bestätigte Aktienkurs an das Backend übermittelt. Der tatsächlich auszuführende Aktienkurs wird vor der Durchführung der Transaktion erneut überprüft. Der Gesamtbetrag einer Transaktion wird ausschließlich innerhalb des Backends berechnet.

Bei einer Kursänderung wird die Transaktion nicht durchgeführt. Stattdessen werden die aktualisierten Preisinformationen mit dem HTTP-Statuscode 409 zurückgegeben. Der Benutzer muss die Transaktion anschließend mit dem aktualisierten Aktienkurs erneut bestätigen.

Die genaue Durchführung eines Aktienkaufs beziehungsweise Aktienverkaufs wird in Kapitel 7 beschrieben.


**Technische Umsetzung der lesenden Portfolio-Endpunkte**

- Die Portfolio-Endpunkte werden in `Backend/api/portfolio.py` implementiert.
- Alle Portfolio-Endpunkte setzen eine gültige Benutzersitzung voraus.
- Die Benutzer-ID wird ausschließlich aus der überprüften Sitzung ermittelt.
- Die Portfolioübersicht enthält die zusammengefassten Aktienbestände sowie deren einzelne aktive Kaufpositionen.
- Die Funktion `build_position_response()` erstellt die Antwortmodelle einzelner Kaufpositionen.
- Ursprüngliche und verbleibende Anschaffungskosten werden getrennt dargestellt.
- Die Funktion `build_transaction_response()` ergänzt Transaktionen um Unternehmensdaten und realisierte Gewinne beziehungsweise Verluste.
- Vollständig verkaufte Kaufpositionen werden nicht in der aktiven Portfolioübersicht angezeigt.
- Zugehörige Transaktionen bleiben weiterhin in der Transaktionshistorie erhalten.
- Kaufinformationen enthalten das verfügbare Guthaben und die maximal kaufbare Aktienanzahl.
- Verkaufsinformationen enthalten die ausgewählte Kaufposition und deren verbleibende Aktienanzahl.
- Fremde und nicht vorhandene Kaufpositionen führen gleichermaßen zu HTTP 404.
- Die lesenden Endpunkte verändern keine gespeicherten Portfolio- oder Finanzdaten.


**Technische Umsetzung der schreibenden Portfolio-Endpunkte**

- Aktienkäufe und Aktienverkäufe werden über die POST-Endpunkte `/portfolio/buy` und `/portfolio/sell` durchgeführt.
- Die Eingabedaten werden durch `BuyStockRequest` beziehungsweise `SellStockRequest` validiert.
- Vor der Handelstransaktion erfolgt eine erneute Kursaktualisierung.
- Bei deaktivierter externer Datenaktualisierung werden Handelstransaktionen abgelehnt.
- Aktualisierte Kursinformationen und der Aktualisierungsstatus werden unabhängig von der Handelstransaktion gespeichert.
- Bei einer Kursänderung wird HTTP 409 mit dem Fehlercode `PRICE_CHANGED` zurückgegeben.
- Die Antwort enthält den neuen Aktienkurs, den neuen Gesamtbetrag und die maximal handelbare Aktienanzahl.
- Unzureichendes Guthaben führt zu HTTP 409 mit dem Fehlercode `INSUFFICIENT_BALANCE`.
- Unzureichender Aktienbestand führt zu HTTP 409 mit dem Fehlercode `INSUFFICIENT_QUANTITY`.
- Fehlende aktuelle Kursinformationen führen zu HTTP 503 mit dem Fehlercode `STOCK_DATA_UNAVAILABLE`.
- Die eigentlichen Handelstransaktionen werden durch den `PortfolioService` durchgeführt.
- Erfolgreiche Handelstransaktionen werden durch die API mit `commit()` bestätigt.
- Fehlgeschlagene Handelstransaktionen werden durch `rollback()` zurückgesetzt.
- Erfolgreiche Käufe und Verkäufe liefern HTTP 201 mit einem `TransactionResponse`.
- Externe Kursabrufe werden in automatisierten Tests durch simulierte Kursdaten ersetzt.




#### 5.3.5 Dividendenübersicht

| HTTP-Methode | Endpunkt | Anfrage | Antwort | Service-Methode |
|---|---|---|---|---|
| GET | /portfolio/dividends | period | DividendResponse | DividendService.calculate_annual_gross_dividends(), DividendService.calculate_annual_net_dividends(), DividendService.calculate_monthly_net_dividends(), DividendService.calculate_quarterly_net_dividends(), DividendService.get_dividend_overview() |

Der gewünschte Darstellungszeitraum wird als Query-Parameter period übermittelt.

| Parameterwert | Darstellungszeitraum |
|---|---|
| MONTHLY | Monatlich |
| QUARTERLY | Vierteljährlich |
| YEARLY | Jährlich |

Die Schnittstelle stellt die erwarteten Dividendeneinnahmen sowie die Dividendenbeiträge der einzelnen Unternehmen entsprechend dem ausgewählten Darstellungszeitraum bereit.

**Technische Umsetzung**

- Der Dividenden-Endpunkt wird in `Backend/api/dividends.py` implementiert.
- Die Antwortmodelle werden in `Backend/schemas/dividends.py` definiert.
- Der Zugriff setzt eine gültige Benutzersitzung voraus.
- Die benötigten Serviceklassen werden über die Funktion `get_dividend_service()` bereitgestellt.
- Die fachlichen Dividendenberechnungen erfolgen im DividendService.
- Der Darstellungszeitraum wird auf MONTHLY, QUARTERLY und YEARLY begrenzt.
- Ohne Angabe eines Darstellungszeitraums wird MONTHLY verwendet.
- Die Funktion `calculate_contribution_percentage()` berechnet den prozentualen Beitrag eines Unternehmens zu den gesamten Nettodividenden.
- Bei unbekannten oder nicht vorhandenen Gesamteinnahmen wird der prozentuale Beitrag mit None zurückgegeben.
- Die Aktualität der Dividendeninformationen wird durch das Attribut `dividend_data_current` dargestellt.
- Fehlende Dividendeninformationen werden nicht als tatsächliche Dividendeneinnahmen von null interpretiert.
- Der Endpunkt verändert keine gespeicherten Daten.


#### 5.3.6 Ausgabenverwaltung

| HTTP-Methode | Endpunkt | Anfrage | Antwort | Service-Methode |
|---|---|---|---|---|
| GET | /expenses | – | ExpenseOverviewResponse | ExpenseService.get_expenses(), ExpenseService.calculate_total_monthly_expenses() |
| POST | /expenses | ExpenseRequest | ExpenseResponse | ExpenseService.add_expense() |
| PUT | /expenses/{expense_id} | expense_id, ExpenseRequest | ExpenseResponse | ExpenseService.update_expense() |
| DELETE | /expenses/{expense_id} | expense_id | – | ExpenseService.delete_expense() |

Für das Hinzufügen und Bearbeiten monatlicher Ausgaben wird dasselbe Anfragemodell verwendet. Die Zuordnung einer Ausgabe beim Bearbeiten oder Löschen erfolgt über die als Pfadparameter übermittelte Ausgaben-ID.

**Technische Umsetzung**

- Die Ausgaben-Endpunkte werden in `Backend/api/expenses.py` implementiert.
- Die Anfrage- und Antwortmodelle werden in `Backend/schemas/expenses.py` definiert.
- Alle Endpunkte setzen eine gültige Benutzersitzung voraus.
- Die Benutzer-ID wird ausschließlich aus der überprüften Sitzung ermittelt.
- Die Eingabedaten werden durch ExpenseRequest validiert.
- Monatliche Ausgabenbeträge werden als Decimal verarbeitet.
- Die fachliche Validierung der Ausgaben erfolgt im ExpenseService.
- Die Ausgabenübersicht enthält sämtliche eigenen Ausgaben und deren Gesamtsumme.
- Doppelte Ausgabenbezeichnungen innerhalb eines Benutzerkontos führen zu HTTP 409 mit EXPENSE_NAME_EXISTS.
- Fremde und nicht vorhandene Ausgaben führen zu HTTP 404 mit EXPENSE_NOT_FOUND.
- Erfolgreiche Ausgabenerstellungen liefern HTTP 201.
- Erfolgreiche Aktualisierungen liefern HTTP 200.
- Erfolgreiche Löschungen liefern HTTP 204 ohne Antwortinhalt.
- Erfolgreiche Änderungen werden durch commit() gespeichert.
- Fehlgeschlagene Änderungen werden durch rollback() zurückgesetzt.
- Monatliche Ausgaben dienen ausschließlich der Berechnung des Deckungsgrades und werden nicht vom virtuellen Guthaben abgezogen.


### 5.4 Pydantic-Modelle

Für die Definition und Validierung der zwischen Frontend und Backend übertragenen Daten werden Pydantic-Modelle verwendet.

Dabei wird zwischen drei Modellarten unterschieden:

| Modellart | Verantwortlichkeit |
|---|---|
| Request-Modelle | Definition und Validierung der vom Frontend übermittelten Anfragedaten |
| Response-Modelle | Definition der vom Backend zurückgegebenen Daten |
| Fehlermodelle | Einheitliche Strukturierung von Fehlermeldungen |

Die Pydantic-Modelle werden unabhängig von den SQLAlchemy-Datenmodellen definiert. Dadurch können neben gespeicherten Daten auch berechnete Ergebnisse übertragen werden.

Sicherheitsrelevante Informationen wie Passwort-Hashes werden nicht an das Frontend übermittelt.
Geldbeträge und andere Decimal-Werte werden im JSON-Format als Zeichenketten übertragen, um Genauigkeitsverluste bei der Datenübertragung zu vermeiden. Für die grafische Darstellung können diese im Frontend bei Bedarf in numerische Werte umgewandelt werden. Verbindliche fachliche Berechnungen erfolgen ausschließlich innerhalb des Backends. Datums- und Zeitangaben werden im ISO-8601-Format übertragen.

Die Angabe None kennzeichnet einen nicht verfügbaren Wert. Fehlende Informationen werden dadurch von tatsächlich vorhandenen Werten von 0 unterschieden.


#### 5.4.1 Request-Modelle

Die Request-Modelle definieren die benötigten Eingabedaten für die jeweiligen API-Endpunkte.
Die Validierung erfolgt entsprechend den in der Anforderungsanalyse festgelegten Eingaberegeln. Fachliche Überprüfungen, beispielsweise die Verfügbarkeit eines Benutzernamens oder eines ausreichenden Guthabens, erfolgen innerhalb der zuständigen Serviceklassen.

| Modell | Attribut | Datentyp | Beschreibung |
|---|---|---|---|
| RegisterRequest | full_name | str | Vollständiger Name |
| | birth_date | date | Geburtsdatum |
| | username | str | Gewünschter Benutzername |
| | password | str | Gewünschtes Passwort |
| | password_confirmation | str | Wiederholung des Passworts |
| LoginRequest | username | str | Benutzername |
| | password | str | Passwort |
| UpdateNameRequest | full_name | str | Neuer vollständiger Name |
| ChangePasswordRequest | current_password | str | Aktuelles Passwort |
| | new_password | str | Neues Passwort |
| | password_confirmation | str | Wiederholung des neuen Passworts |
| DeleteUserRequest | password | str | Passwort zur Bestätigung der Kontolöschung |
| BuyStockRequest | stock_id | int | ID der zu kaufenden Aktie |
| | quantity | int | Anzahl der zu kaufenden Aktien |
| | confirmed_price | Decimal | Zuletzt vom Benutzer bestätigter Aktienkurs |
| SellStockRequest | position_id | int | ID der ausgewählten Kaufposition |
| | quantity | int | Anzahl der zu verkaufenden Aktien |
| | confirmed_price | Decimal | Zuletzt vom Benutzer bestätigter Aktienkurs |
| ExpenseRequest | expense_name | str | Bezeichnung der monatlichen Ausgabe |
| | monthly_amount | Decimal | Monatlicher Ausgabenbetrag |

Pfad- und Query-Parameter werden direkt durch FastAPI entgegengenommen und validiert. Hierfür werden keine zusätzlichen Request-Modelle benötigt.

| Parameter | Datentyp | Einschränkungen |
|---|---|---|
| stock_id | int | Positive ganze Zahl |
| position_id | int | Positive ganze Zahl |
| expense_id | int | Positive ganze Zahl |
| start_date | datetime | Gültiger Beginn des Abfragezeitraums |
| end_date | datetime | Gültiges Ende des Abfragezeitraums, nicht vor start_date |
| period | str | MONTHLY, QUARTERLY oder YEARLY |


#### 5.4.2 Response-Modelle

Die Response-Modelle definieren die Datenstrukturen, welche vom Backend an das Frontend zurückgegeben werden.

Bereits definierte Response-Modelle können innerhalb weiterer Response-Modelle wiederverwendet werden. Dadurch werden wiederholte Attributdefinitionen vermieden.

**Benutzerverwaltung**

| Modell | Attribut | Datentyp | Beschreibung |
|---|---|---|---|
| TokenResponse | access_token | str | JWT-Token |
| | token_type | str | Typ des Tokens: bearer |
| | expires_at | datetime | Ablaufzeitpunkt des Tokens |
| UserResponse | user_id | int | Eindeutige Benutzer-ID |
| | full_name | str | Vollständiger Name |
| | birth_date | date | Geburtsdatum |
| | username | str | Benutzername |

Passwort-Hashes und weitere interne Sitzungsinformationen sind nicht Bestandteil der zurückgegebenen Benutzerdaten.


**Dashboard**

| Modell | Attribut | Datentyp | Beschreibung |
|---|---|---|---|
| DashboardResponse | cash_balance | Decimal | Aktuelles virtuelles Guthaben |
| | invested_capital | Decimal | Einkaufswert der gehaltenen Aktien (Ergänzung 27.11.2026) |
| | portfolio_value | Decimal \| None | Aktueller Depotwert |
| | unrealized_profit_loss | Decimal \| None | Nicht realisierter Gewinn oder Verlust in Euro |
| | unrealized_profit_loss_percentage | Decimal \| None | Nicht realisierter Gewinn oder Verlust in Prozent |
| | realized_profit_loss | Decimal | Summe der realisierten Gewinne und Verluste aller Verkäufe in Euro (Ergänzung 27.11.2026) |
| | monthly_net_dividends | Decimal \| None | Erwartete monatliche Nettodividende, None bei unbekannter Dividende (Ergänzung 27.11.2026) |
| | coverage_ratio | Decimal \| None | Deckungsgrad in Prozent |
| | stock_data_current | bool | Aktualität der Kursdaten der gehaltenen Aktien |
| | dividend_data_current | bool | Aktualität der Dividendeninformationen der gehaltenen Aktien |
| | total_monthly_expenses | Decimal | Monatliche Gesamtausgaben |
| PortfolioHistoryResponse | portfolio_value | Decimal | Historischer Portfoliowert |
| | recorded_at | datetime | Tatsächlicher Erfassungszeitpunkt |
| | recording_type | str | Anlass der Speicherung |

Die monatlichen Gesamtausgaben werden zusätzlich übertragen, damit das Frontend zwischen einem aufgrund fehlender Ausgaben und einem aufgrund fehlender Dividendeninformationen nicht berechenbaren Deckungsgrad unterscheiden kann.


**Aktienübersicht**

| Modell | Attribut | Datentyp | Beschreibung |
|---|---|---|---|
| StockResponse | stock_id | int | Eindeutige Aktien-ID |
| | company_name | str | Unternehmensname |
| | ticker | str | Aktienkürzel |
| | current_price | Decimal \| None | Zuletzt erfolgreich abgerufener Aktienkurs |
| | previous_close | Decimal \| None | Vorheriger Schlusskurs |
| | price_change | Decimal \| None | Absolute Kursveränderung in Euro |
| | price_change_percentage | Decimal \| None | Prozentuale Kursveränderung |
| | annual_dividend | Decimal \| None | Jährliche Dividende je Aktie |
| | dividend_yield | Decimal \| None | Dividendenrendite in Prozent |
| | dividend_frequency | str \| None | Ausschüttungsrhythmus |
| | last_updated | datetime \| None | Letzte erfolgreiche Kursaktualisierung |
| | dividend_updated | datetime \| None | Letzte erfolgreiche Aktualisierung der Dividendeninformationen |
| | price_update_successful | bool | Erfolg des letzten Kursabrufs |
| | stock_data_current | bool | Aktualität und Gültigkeit der Kursdaten |
| StockHistoryResponse | recorded_at | datetime | Tatsächlicher Erfassungszeitpunkt |
| | price | Decimal | Historischer Aktienkurs |
| | performance_percentage | Decimal | Prozentuale Kursentwicklung gegenüber dem ersten verfügbaren Kurs des abgefragten Zeitraums |


**Portfolio**

| Modell | Attribut | Datentyp | Beschreibung |
|---|---|---|---|
| PortfolioResponse | portfolio_value | Decimal \| None | Gesamter aktueller Depotwert |
| | unrealized_profit_loss | Decimal \| None | Gesamter nicht realisierter Gewinn oder Verlust in Euro |
| | unrealized_profit_loss_percentage | Decimal \| None | Gesamter nicht realisierter Gewinn oder Verlust in Prozent |
| | stocks | list[PortfolioStockResponse] | Liste der zusammengefassten Aktienbestände |
| PortfolioStockResponse | stock | StockResponse | Zugehörige Aktieninformationen |
| | total_quantity | int | Insgesamt gehaltene Aktienanzahl des Unternehmens |
| | remaining_cost | Decimal | Ursprüngliche Anschaffungskosten der verbleibenden Aktien |
| | current_value | Decimal \| None | Aktueller Wert des Aktienbestands |
| | unrealized_profit_loss | Decimal \| None | Nicht realisierter Gewinn oder Verlust in Euro |
| | unrealized_profit_loss_percentage | Decimal \| None | Nicht realisierter Gewinn oder Verlust in Prozent |
| | positions | list[PortfolioPositionResponse] | Zugehörige aktive Kaufpositionen |
| PortfolioPositionResponse | position_id | int | Eindeutige Positions-ID |
| | purchase_date | datetime | Zeitpunkt des Aktienkaufs |
| | original_quantity | int | Ursprünglich gekaufte Aktienanzahl |
| | remaining_quantity | int | Verbleibende Aktienanzahl |
| | purchase_price | Decimal | Ursprünglicher Kaufkurs je Aktie |
| | original_cost | Decimal | Ursprünglicher Gesamtkaufpreis |
| | remaining_cost | Decimal | Anschaffungskosten der verbleibenden Aktien |
| | current_value | Decimal \| None | Aktueller Wert der verbleibenden Aktien |
| | unrealized_profit_loss | Decimal \| None | Nicht realisierter Gewinn oder Verlust in Euro |
| | unrealized_profit_loss_percentage | Decimal \| None | Nicht realisierter Gewinn oder Verlust in Prozent |

Das PortfolioResponse-Modell enthält sämtliche aktuell gehaltenen Aktien, zusammengefasst nach Unternehmen. Jedes Unternehmen enthält wiederum die zugehörigen aktiven Kaufpositionen.


**Aktienkauf, Aktienverkauf und Transaktionshistorie**

| Modell | Attribut | Datentyp | Beschreibung |
|---|---|---|---|
| BuyStockInfoResponse | stock | StockResponse | Informationen zur ausgewählten Aktie |
| | cash_balance | Decimal | Verfügbares virtuelles Guthaben |
| | max_buyable_quantity | int | Maximal kaufbare Aktienanzahl |
| SellStockInfoResponse | stock | StockResponse | Informationen zur ausgewählten Aktie |
| | position | PortfolioPositionResponse | Informationen zur ausgewählten Kaufposition |
| | max_sellable_quantity | int | Maximal verkaufbare Aktienanzahl |
| TransactionResponse | transaction_id | int | Eindeutige Transaktions-ID |
| | position_id | int | Zugehörige Positions-ID |
| | company_name | str | Unternehmensname |
| | ticker | str | Aktienkürzel |
| | transaction_type | str | BUY oder SELL |
| | transaction_date | datetime | Zeitpunkt der Transaktion |
| | quantity | int | Gehandelte Aktienanzahl |
| | transaction_price | Decimal | Ausgeführter Aktienkurs |
| | total_amount | Decimal | Tatsächlich gebuchter Gesamtbetrag |
| | realized_profit_loss | Decimal \| None | Realisierter Gewinn oder Verlust in Euro |
| | realized_profit_loss_percentage | Decimal \| None | Realisierter Gewinn oder Verlust in Prozent |

Bei Kauftransaktionen besitzen die Attribute für realisierte Gewinne und Verluste den Wert None.
Das TransactionResponse-Modell wird sowohl nach erfolgreich durchgeführten Aktienkäufen und Aktienverkäufen als auch für die Transaktionshistorie verwendet.

**Technische Umsetzung der Portfolio-Schemas**

- Die Anfrage- und Antwortmodelle des Portfolios
  werden in Backend/schemas/portfolio.py definiert.
- BuyStockRequest und SellStockRequest enthalten
  den zuletzt vom Benutzer bestätigten Aktienkurs.
- Aktien-IDs, Positions-IDs und Aktienanzahlen
  müssen positive Ganzzahlen sein.
- Durch strict=True werden automatische
  Typumwandlungen bei Ganzzahlen verhindert.
- Bestätigte Aktienkurse werden als Decimal
  verarbeitet und auf positive Beträge mit
  maximal zwei relevanten Nachkommastellen
  begrenzt.
- PortfolioResponse enthält die zusammengefassten
  Aktienbestände als PortfolioStockResponse.
- Jeder Aktienbestand enthält seine zugehörigen
  Kaufpositionen als PortfolioPositionResponse.
- Aktieninformationen werden durch Wiederverwendung
  des StockResponse-Modells eingebunden.
- Ursprüngliche und verbleibende Anschaffungskosten
  werden getrennt dargestellt.
- TransactionResponse unterscheidet zwischen
  den Transaktionstypen BUY und SELL.
- Bei Kauftransaktionen sind realisierte Gewinne
  und Verluste nicht vorhanden und besitzen
  deshalb den Wert None.
- Fachliche Berechnungen und Überprüfungen
  erfolgen weiterhin in den Serviceklassen.



**Dividendenübersicht**

| Modell | Attribut | Datentyp | Beschreibung |
|---|---|---|---|
| DividendResponse | period | str | Ausgewählter Darstellungszeitraum |
| | annual_gross_dividends | Decimal \| None | Erwartete jährliche Brutto-Dividenden |
| | annual_net_dividends | Decimal \| None | Erwartete jährliche Netto-Dividenden |
| | monthly_net_dividends | Decimal \| None | Erwartete durchschnittliche monatliche Netto-Dividenden |
| | quarterly_net_dividends | Decimal \| None | Erwartete durchschnittliche vierteljährliche Netto-Dividenden |
| | dividend_data_current | bool | Aktualität der verwendeten Dividendeninformationen |
| | contributions | list[DividendContributionResponse] | Dividendenbeiträge der einzelnen Unternehmen |
| DividendContributionResponse | stock_id | int | Eindeutige Aktien-ID |
| | company_name | str | Unternehmensname |
| | ticker | str | Aktienkürzel |
| | quantity | int | Aktuell gehaltene Aktienanzahl |
| | dividend_frequency | str \| None | Ausschüttungsrhythmus |
| | annual_dividend_per_share | Decimal \| None | Jährliche Brutto-Dividende je Aktie |
| | net_dividend | Decimal \| None | Erwarteter Nettodividendenbetrag des Unternehmens für den ausgewählten Zeitraum |
| | contribution_percentage | Decimal \| None | Prozentualer Anteil an den gesamten erwarteten Dividendeneinnahmen |
| | dividend_updated | datetime \| None | Letzte erfolgreiche Aktualisierung der Dividendeninformationen |

Sind die gesamten erwarteten Dividendeneinnahmen unbekannt oder betragen diese 0 €, wird der prozentuale Dividendenbeitrag mit None zurückgegeben.


**Ausgabenverwaltung**

| Modell | Attribut | Datentyp | Beschreibung |
|---|---|---|---|
| ExpenseResponse | expense_id | int | Eindeutige Ausgaben-ID |
| | expense_name | str | Bezeichnung der monatlichen Ausgabe |
| | monthly_amount | Decimal | Monatlicher Ausgabenbetrag |
| ExpenseOverviewResponse | expenses | list[ExpenseResponse] | Liste sämtlicher monatlicher Ausgaben |
| | total_monthly_expenses | Decimal | Summe der monatlichen Ausgaben |


#### 5.4.3 Fehlermodelle

Für sämtliche fehlerhaften API-Anfragen wird eine einheitliche Antwortstruktur verwendet. Dadurch kann das Frontend Fehler unabhängig vom aufgerufenen API-Endpunkt verarbeiten und verständliche Fehlermeldungen anzeigen.

| Modell | Attribut | Datentyp | Beschreibung |
|---|---|---|---|
| ErrorResponse | error_code | str | Eindeutiger anwendungsspezifischer Fehlercode |
| | message | str | Verständliche deutsche Fehlermeldung |
| | field_errors | list[FieldErrorResponse] \| None | Liste fehlerhafter Eingabefelder |
| | details | PriceChangedDetails \| None | Zusätzliche strukturierte Informationen bei Kursänderungen |
| FieldErrorResponse | field | str | Betroffenes Eingabefeld |
| | message | str | Beschreibung des Eingabefehlers |
| PriceChangedDetails | confirmed_price | Decimal | Zuletzt vom Benutzer bestätigter Aktienkurs |
| | current_price | Decimal | Neu abgerufener Aktienkurs |
| | new_total_amount | Decimal | Neu berechneter Gesamtbetrag |
| | max_quantity | int | Aktualisierte maximal kaufbare beziehungsweise verkaufbare Aktienanzahl |

Bei einer Kursänderung wird der Fehlercode PRICE_CHANGED verwendet. Die aktualisierten Preisinformationen werden im Attribut details zurückgegeben. Bei Fehlern einzelner Eingabefelder enthält das Attribut field_errors die entsprechenden Informationen. Nicht benötigte optionale Attribute besitzen den Wert None.


### 5.5 HTTP-Statuscodes und Fehlerbehandlung

Die API verwendet HTTP-Statuscodes, um den Erfolg oder das Fehlschlagen einer Anfrage zu kennzeichnen.
Zusätzlich werden anwendungsspezifische Fehlercodes verwendet, damit unterschiedliche Fehlerursachen mit demselben HTTP-Statuscode eindeutig unterschieden werden können.


#### 5.5.1 Erfolgreiche Anfragen

| HTTP-Statuscode | Bezeichnung | Verwendung |
|---|---|---|
| 200 | OK | Erfolgreicher Datenabruf, Anmeldung oder Änderung mit Antwortdaten |
| 201 | Created | Erfolgreiche Registrierung, Erstellung einer Kauf- oder Verkaufstransaktion oder Hinzufügen einer Ausgabe |
| 204 | No Content | Erfolgreiche Abmeldung, Passwortänderung oder Löschung einer Ausgabe beziehungsweise eines Benutzerkontos |

Bei Antworten mit dem HTTP-Statuscode 204 werden keine zusätzlichen Antwortdaten übertragen.


#### 5.5.2 Fehlerhafte Anfragen

| HTTP-Statuscode | Bezeichnung | Verwendung |
|---|---|---|
| 400 | Bad Request | Fachlich ungültige Anfrage |
| 401 | Unauthorized | Fehlende, ungültige oder abgelaufene Authentifizierung |
| 403 | Forbidden | Fehlende Berechtigung oder falsches Passwort bei einer geschützten Aktion |
| 404 | Not Found | Angefragter Datensatz ist nicht vorhanden oder nicht dem angemeldeten Benutzer zugeordnet |
| 409 | Conflict | Konflikt mit dem aktuellen Zustand der Anwendung |
| 422 | Unprocessable Content | Ungültige Eingabedaten |
| 500 | Internal Server Error | Unerwarteter interner Fehler |
| 503 | Service Unavailable | Benötigte aktuelle externe Kursdaten sind nicht verfügbar |

Die Standardfehlermeldungen von FastAPI und Pydantic werden in das einheitliche ErrorResponse-Modell überführt.


#### 5.5.3 Anwendungsspezifische Fehlercodes

| Fehlercode | HTTP-Statuscode | Bedeutung |
|---|---|---|
| INVALID_CREDENTIALS | 401 | Benutzername oder Passwort bei der Anmeldung falsch |
| INVALID_TOKEN | 401 | JWT-Token fehlt oder ist ungültig |
| SESSION_EXPIRED | 401 | Benutzersitzung ist abgelaufen |
| SESSION_INVALID | 401 | Benutzersitzung ist nicht mehr vorhanden |
| INVALID_PASSWORD | 403 | Aktuelles Passwort bei einer geschützten Aktion falsch |
| USERNAME_EXISTS | 409 | Benutzername bereits vergeben |
| EXPENSE_NAME_EXISTS | 409 | Ausgabenbezeichnung innerhalb des Benutzerkontos bereits vorhanden |
| PRICE_CHANGED | 409 | Aktienkurs hat sich gegenüber dem zuletzt bestätigten Kurs verändert |
| INSUFFICIENT_BALANCE | 409 | Virtuelles Guthaben reicht für den Aktienkauf nicht aus |
| INSUFFICIENT_QUANTITY | 409 | Verfügbarer Aktienbestand reicht für den Aktienverkauf nicht aus |
| STOCK_NOT_FOUND | 404 | Angefragte Aktie nicht vorhanden |
| POSITION_NOT_FOUND | 404 | Kaufposition nicht vorhanden oder nicht dem angemeldeten Benutzer zugeordnet |
| EXPENSE_NOT_FOUND | 404 | Ausgabe nicht vorhanden oder nicht dem angemeldeten Benutzer zugeordnet |
| VALIDATION_ERROR | 422 | Übermittelte Eingabedaten sind ungültig |
| STOCK_DATA_UNAVAILABLE | 503 | Benötigter gültiger aktueller Aktienkurs nicht verfügbar |
| INTERNAL_ERROR | 500 | Unerwarteter interner Fehler |

Die Fehlerbehandlung erfolgt zentral innerhalb des Backends. Das Frontend verarbeitet die zurückgegebenen Fehlercodes und zeigt dem Benutzer verständliche Fehlermeldungen an.

Fehlerhafte Anfragen dürfen nicht zu unvollständigen fachlichen Datenänderungen führen. Bei fehlgeschlagenen Datenbanktransaktionen werden sämtliche zugehörigen Änderungen rückgängig gemacht.

Bei fehlenden oder ungültigen Benutzersitzungen wird der Zugriff auf geschützte Funktionen verweigert. Das Frontend entfernt den nicht mehr gültigen JWT-Token und leitet den Benutzer zur Anmeldeseite weiter.

Fehlende Aktien- oder Dividendeninformationen werden bei reinen Datenabfragen entsprechend ihrer Verfügbarkeit mit None beziehungsweise mit einem Aktualitätshinweis zurückgegeben. Aktienkäufe und Aktienverkäufe ohne gültigen aktuellen Kurs werden abgelehnt.

Technische Fehlerdetails werden ausschließlich innerhalb des Backends protokolliert. Passwörter, JWT-Tokens und andere sicherheitsrelevante Informationen dürfen nicht in Fehlermeldungen oder Protokolldaten enthalten sein.


**Technische Umsetzung der zentralen Fehlerbehandlung**

- Die zentralen Fehlerbehandlungsfunktionen werden in `Backend/api/errors.py` implementiert.
- Die einheitlichen Fehlermodelle werden in `Backend/schemas/errors.py` definiert.
- Die Fehlerbehandlungsfunktionen werden in `Backend/main.py` registriert.
- Die Funktion `resolve_http_error()` ordnet HTTP-Fehlern anwendungsspezifische Fehlercodes und verständliche Fehlermeldungen zu.
- Die Funktion `http_exception_handler()` überführt HTTP-Ausnahmen in das einheitliche ErrorResponse-Modell.
- Die Funktion `validation_error_handler()` verarbeitet fehlerhafte Eingabedaten.
- Bekannte Eingabefelder werden innerhalb von field_errors angegeben.
- Unbekannte Eingabefelder werden durch die allgemeine Bezeichnung request ersetzt.
- Ursprüngliche Eingabewerte und interne Validierungsinformationen werden nicht an das Frontend übertragen.
- Die Funktion `internal_error_handler()` verarbeitet unerwartete interne Fehler.
- Unerwartete interne Fehler führen zu HTTP 500 mit dem Fehlercode INTERNAL_ERROR.
- Innerhalb der zentralen Fehlerbehandlung wird ausschließlich der Typ unerwarteter Exceptions protokolliert.
- Authentifizierungsheader bleiben bei der Umwandlung von HTTP-Fehlern erhalten.
- Bereits strukturierte Fehlerantworten der Handels- und Ausgaben-Endpunkte bleiben unverändert.
- Die Rückabwicklung fehlgeschlagener Datenbanktransaktionen erfolgt weiterhin innerhalb der zuständigen API-Endpunkte.

**Zusätzliche allgemeine Fehlercodes**

| Fehlercode | HTTP-Statuscode | Bedeutung |
|---|---|---|
| INVALID_REQUEST | 400 | Fachlich ungültige Anfrage |
| FORBIDDEN | 403 | Zugriff nicht erlaubt |
| NOT_FOUND | 404 | Angeforderte Ressource nicht vorhanden |
| METHOD_NOT_ALLOWED | 405 | HTTP-Methode nicht erlaubt |
| CONFLICT | 409 | Allgemeiner Datenkonflikt |
| TRADE_CONFLICT | 409 | Konflikt während einer Handelstransaktion |
| DATABASE_UNAVAILABLE | 503 | Datenbank nicht erreichbar |
| HTTP_ERROR | Variabel | Sonstiger HTTP-Fehler |

Die zusätzlichen allgemeinen Fehlercodes ermöglichen eine einheitliche Behandlung technischer Fehler und solcher Fehler, die noch keiner spezifischen fachlichen Fehlerursache zugeordnet werden können.

Die genauere Unterscheidung einzelner Authentifizierungs- und Transaktionsfehler erfolgt im Rahmen der weiteren Backend-Überprüfung.


**Fachliche Exceptions und Transaktionssicherheit**

- Fachliche Exceptions werden in `Backend/services/exceptions.py` definiert.
- Die Exception UsernameExistsError kennzeichnet einen bereits vergebenen Benutzernamen.
- UsernameExistsError erbt von ValueError.
- Die Registrierungs-API behandelt UsernameExistsError getrennt von anderen Validierungsfehlern.
- Doppelte Benutzernamen führen zu HTTP 409 mit dem Fehlercode USERNAME_EXISTS.
- Die Eindeutigkeit von Benutzernamen wird unabhängig von der Groß- und Kleinschreibung überprüft.
- Die Transaktionssicherheit von Aktienkäufen und Aktienverkäufen wird durch gezielt ausgelöste Fehler überprüft.
- Hierfür wird die Speicherung der Portfoliohistorie während einer Handelstransaktion unterbrochen.
- Bei fehlgeschlagenen Handelstransaktionen dürfen keine Änderungen am Guthaben, Aktienbestand, an den Transaktionen oder der Portfoliohistorie dauerhaft gespeichert werden.
- Die Überprüfung erfolgt sowohl innerhalb der ursprünglichen Datenbanksitzung als auch innerhalb einer neuen Datenbanksitzung.
- Abschließend wird überprüft, ob nach einem fehlgeschlagenen Handel weiterhin erfolgreiche Handelstransaktionen durchgeführt werden können.


**Differenzierung von Sitzungsfehlern**

- InvalidTokenError kennzeichnet fehlende, manipulierte oder ungültige JWT-Token.
- SessionExpiredError kennzeichnet abgelaufene JWT-Token oder abgelaufene Datenbanksitzungen.
- SessionInvalidError kennzeichnet nicht vorhandene oder nicht übereinstimmende Benutzersitzungen.
- Die drei fachlichen Exceptions erben von PermissionError.
- Die Überprüfung des JWT-Tokens und der zugehörigen Datenbanksitzung erfolgt innerhalb des UserService.
- Die API-Dependencies leiten fachliche Sitzungsfehler an die zentrale Fehlerbehandlung weiter.
- Die Funktion session_error_handler() überführt die fachlichen Exceptions in einheitliche ErrorResponse-Modelle.
- Sämtliche Sitzungsfehler liefern HTTP 401 und den Authentifizierungsheader WWW-Authenticate: Bearer.
- Ungültige Token führen zum Fehlercode INVALID_TOKEN.
- Abgelaufene Sitzungen führen zum Fehlercode SESSION_EXPIRED.
- Nicht mehr vorhandene oder ungültige Sitzungen führen zum Fehlercode SESSION_INVALID.
- Nach einer erfolgreichen Abmeldung kann der bisherige JWT-Token nicht mehr verwendet werden.
- Eine erneute Anmeldung erzeugt eine neue Benutzersitzung.
- Das Frontend kann die unterschiedlichen Sitzungsfehler anhand der Fehlercodes erkennen und den Benutzer zur Anmeldeseite weiterleiten.


### 5.6 Sequenzdiagramm zur API-Kommunikation

Das Sequenzdiagramm veranschaulicht die Kommunikation zwischen Browser, Frontend, Backend und Datenbank am Beispiel des Abrufens der Dashboard-Daten.

```mermaid
sequenceDiagram
    actor U as Benutzer
    participant B as Browser
    participant F as Frontend / APIClient
    participant A as Backend-API
    participant S as Serviceklassen
    participant D as SQLite

    U->>B: Dashboard öffnen
    B->>F: GET /data/dashboard + JWT
    F->>A: GET /api/v1/dashboard + JWT

    A->>S: Benutzersitzung überprüfen
    S->>D: Sitzung und Benutzer abrufen
    D-->>S: Sitzungs- und Benutzerdaten
    S-->>A: Ergebnis der Überprüfung

    alt Gültige Benutzersitzung
        A->>S: Dashboard-Kennzahlen abrufen
        S->>D: Benötigte Daten abrufen
        D-->>S: Gespeicherte Daten
        S->>S: Kennzahlen berechnen
        S-->>A: Dashboard-Kennzahlen
        A-->>F: HTTP 200 + JSON
        F-->>B: HTTP 200 + JSON
        B-->>U: Dashboard anzeigen
    else Ungültige Benutzersitzung
        A-->>F: HTTP 401
        F-->>B: HTTP 401
        B->>B: Token entfernen
        B-->>U: Weiterleitung zur Anmeldung
    end
```

Die Kommunikation zwischen Frontend und Backend erfolgt über HTTP. Der Zugriff auf die Datenbank erfolgt ausschließlich durch das Backend.

## 6. Frontend-Struktur

Das Frontend stellt die Benutzeroberfläche von DividendLife bereit und ermöglicht dem Benutzer die Interaktion mit den Funktionen des Backends. Die fachliche Verarbeitung und dauerhafte Speicherung der Daten erfolgen ausschließlich innerhalb des Backends.


### 6.1 Technischer Aufbau

Das Frontend wird als eigenständige Python-Anwendung mithilfe von FastAPI umgesetzt.

| Technologie | Verantwortlichkeit |
|---|---|
| Python | Serverseitige Verarbeitung |
| FastAPI | Bereitstellung der HTML-Seiten und Frontend-Datenrouten |
| Jinja2 | Erstellung und Wiederverwendung von HTML-Vorlagen |
| HTML | Struktur der Benutzeroberfläche |
| CSS | Gestaltung der Benutzeroberfläche |
| JavaScript | Dynamische Aktualisierung und Benutzerinteraktionen |
| Chart.js | Darstellung von Diagrammen |
| Requests | HTTP-Kommunikation mit dem Backend |

Frontend und Backend werden unabhängig voneinander gestartet.

| Anwendung | Lokale Adresse |
|---|---|
| Frontend | http://127.0.0.1:8001 |
| Backend | http://127.0.0.1:8000 |

Der Benutzer greift über seinen Webbrowser auf die Adresse des Frontends zu. Das Frontend besitzt keinen direkten Zugriff auf die Datenbank oder die externe Aktiendatenquelle.


### 6.2 Seitenstruktur und Navigation

Die Benutzeroberfläche wird in verschiedene HTML-Seiten unterteilt. Jede Seite besitzt eine eigene Frontend-Route und eine zugehörige Jinja2-Vorlage.

| Seite | URL-Pfad | HTML-Vorlage | Anmeldung erforderlich |
|---|---|---|---|
| Login | /login | login.html | Nein |
| Registrierung | /register | register.html | Nein |
| Dashboard | /dashboard | dashboard.html | Ja |
| Aktienübersicht | /stocks | stocks.html | Ja |
| Aktienkauf | /stocks/{stock_id}/buy | buy.html | Ja |
| Portfolioübersicht | /portfolio | portfolio.html | Ja |
| Dividendenübersicht | /portfolio/dividends | dividends.html | Ja |
| Transaktionshistorie | /portfolio/transactions | transactions.html | Ja |
| Aktienverkauf | /portfolio/{position_id}/sell | sell.html | Ja |
| Einstellungen | /settings | settings.html | Ja |

Die Anmeldung ist für die Nutzung der geschützten Funktionen und den Abruf personenbezogener Daten erforderlich. Beim erstmaligen Aufruf der Anwendung wird abhängig von der vorhandenen Benutzersitzung die Login-Seite oder das Dashboard geöffnet.

**Hauptnavigation**

Die horizontale Hauptnavigation enthält folgende Bereiche:

1. Dashboard
2. Aktienübersicht
3. Portfolio
4. Einstellungen

Zusätzlich befindet sich ein Abmeldebutton in der Hauptnavigation.

**Portfolio-Navigation**

Innerhalb des Portfoliobereichs wird eine zusätzliche Navigation bereitgestellt:

1. Übersicht
2. Dividenden
3. Transaktionen

Die Kauf- und Verkaufsseiten sind nicht Bestandteil der Navigation. Sie werden über die entsprechenden Aktionen in der Aktienübersicht beziehungsweise Portfolioübersicht aufgerufen.

Die jeweils aktive Seite wird innerhalb der Navigation hervorgehoben.


### 6.3 Kommunikation mit dem Backend

Die Kommunikation zwischen Browser, Frontend und Backend erfolgt über HTTP-Anfragen.

Dabei wird zwischen drei Arten von Schnittstellen unterschieden:

| Schnittstelle | Beispiel | Verantwortlichkeit |
|---|---|---|
| Frontend-Seitenroute | /dashboard | Bereitstellung einer HTML-Seite |
| Frontend-Datenroute | /data/dashboard | Entgegennahme und Weiterleitung von Datenanfragen des Browsers |
| Backend-API | /api/v1/dashboard | Fachliche Verarbeitung und Bereitstellung der angeforderten Daten |

Die HTML-Seiten werden mithilfe von Jinja2 innerhalb des Python-Frontends bereitgestellt. JavaScript ruft die benötigten Daten über die Frontend-Datenrouten ab. Diese verwenden die bereits definierte APIClient-Klasse zur Kommunikation mit dem Backend. Die Frontend-Datenrouten orientieren sich hinsichtlich ihrer Pfade und HTTP-Methoden an den Backend-Endpunkten aus Kapitel 5.3.

| Frontend-Datenroute | Backend-Endpunkt |
|---|---|
| /data/auth/login | /api/v1/auth/login |
| /data/dashboard | /api/v1/dashboard |
| /data/stocks | /api/v1/stocks |
| /data/portfolio | /api/v1/portfolio |
| /data/portfolio/buy | /api/v1/portfolio/buy |
| /data/expenses | /api/v1/expenses |

Dieses Schema wird entsprechend auf die übrigen API-Endpunkte übertragen. Das Frontend übernimmt die Weiterleitung der Anfragen und die Aufbereitung der zurückgegebenen Daten für die Benutzeroberfläche. HTTP-Statuscodes und anwendungsspezifische Fehlermeldungen werden an den Browser weitergegeben und dort entsprechend verarbeitet. Fachliche Berechnungen, Berechtigungsprüfungen und Datenbankoperationen erfolgen weiterhin ausschließlich im Backend.


### 6.4 Verwaltung der Benutzersitzung

Der bei der Registrierung oder Anmeldung zurückgegebene JWT-Token wird im sessionStorage des Browsers gespeichert. Dadurch bleibt der Token beim Wechsel zwischen den Seiten und beim Aktualisieren einer Seite innerhalb desselben Tabs erhalten. Bei geschützten Datenanfragen wird der Token im Authorization-Header an das Python-Frontend übermittelt. Der APIClient leitet diesen an das Backend weiter. Da das Python-Frontend nicht unmittelbar auf den sessionStorage des Browsers zugreifen kann, werden die HTML-Vorlagen zunächst ohne personenbezogene Daten bereitgestellt. Anschließend überprüft JavaScript das Vorhandensein eines JWT-Tokens und ruft die benötigten Daten über die Frontend-Datenrouten ab. Personenbezogene Daten werden erst nach erfolgreicher Überprüfung der Benutzersitzung durch das Backend angezeigt.

| Situation | Verhalten des Frontends |
|---|---|
| Erfolgreiche Registrierung oder Anmeldung | JWT-Token speichern und Dashboard öffnen |
| Seitenwechsel oder Seitenaktualisierung | Vorhandenen JWT-Token weiterverwenden |
| Fehlender JWT-Token | Weiterleitung zur Login-Seite |
| Ungültiger oder abgelaufener JWT-Token | Token entfernen und zur Login-Seite weiterleiten |
| Erfolgreiche Abmeldung | Token entfernen und zur Login-Seite weiterleiten |
| Erfolgreiche Kontolöschung | Token entfernen und zur Login-Seite weiterleiten |
| Schließen des Tabs oder Browsers | Token wird normalerweise durch den Browser entfernt |

Die Gültigkeitsdauer des JWT-Tokens entspricht der in Kapitel 3 festgelegten Sitzungsdauer von 60 Minuten. Das Frontend verlängert die Gültigkeitsdauer nicht automatisch. Bei der Wiederherstellung geschlossener Browser-Tabs kann unter Umständen auch der sessionStorage wiederhergestellt werden. Die Gültigkeit der Sitzung wird deshalb unabhängig davon bei jeder geschützten Anfrage durch das Backend überprüft.


### 6.5 Dynamische Aktualisierung und Benutzerinteraktionen

JavaScript ermöglicht die dynamische Aktualisierung einzelner Inhalte, ohne die gesamte HTML-Seite neu laden zu müssen.


#### 6.5.1 Automatische Aktualisierung

Die Aktualisierung der Benutzeroberfläche erfolgt durch regelmäßige HTTP-Anfragen an die Frontend-Datenrouten. Dieses Verfahren wird als Polling bezeichnet.

| Bereich | Aktualisierungsintervall beziehungsweise Auslöser |
|---|---|
| Dashboard-Kennzahlen | Alle 20 Sekunden |
| Historische Portfolioentwicklung | Beim Öffnen und alle 60 Sekunden |
| Aktienübersicht | Alle 20 Sekunden |
| Historische Aktienkurse | Bei Änderung der Auswahl und alle 60 Sekunden |
| Portfolioübersicht | Alle 20 Sekunden |
| Dividendenübersicht | Alle 20 Sekunden |
| Transaktionshistorie | Beim Öffnen und nach eigenen Transaktionen |
| Einstellungen | Beim Öffnen und nach Änderungen |
| Kauf- und Verkaufsseite | Beim Öffnen, bei abschließender Bestätigung und alle 20 Sekunden als reine Kursprüfung (Ergänzung 30.11.2026) |

Beim erstmaligen Öffnen einer Seite werden die benötigten Daten unmittelbar abgerufen. Es werden ausschließlich die Daten der aktuell geöffneten Seite regelmäßig aktualisiert. Nach erfolgreichen Änderungen werden die betroffenen Informationen unmittelbar erneut abgerufen.
Beim Verlassen einer Seite werden die zugehörigen Aktualisierungsintervalle beendet. Eine neue automatische Anfrage wird erst gestartet, wenn die vorherige Anfrage desselben Aktualisierungsvorgangs abgeschlossen ist. Auf den Kauf- und Verkaufsseiten wird der vom Benutzer bestätigte Aktienkurs nicht automatisch überschrieben. Die erneute Kursüberprüfung erfolgt entsprechend dem in Kapitel 5 beschriebenen Verfahren.

> **Ergänzung vom 30.11.2026 (Kursprüfung bei offener Seite):** Damit ein Benutzer eine längere offene Kauf- oder Verkaufsseite nicht mit einem veralteten Kurs verwendet, prüft `trade.js` alle 20 Sekunden (`checkTradePrice`, `createPoller`), ob sich der Kurs geändert hat. Eine Änderung wird nur als Hinweis mit dem Button "Neuen Kurs übernehmen" angezeigt. Der bestätigte Kurs wird **nie automatisch überschrieben**; erst der Klick lädt Kurs, maximale Anzahl und Gesamtbetrag neu. Bei offenem Bestätigungsdialog oder laufender Transaktion findet keine Prüfung statt. Die Absicherung durch `PRICE_CHANGED` im Backend bleibt unverändert. Siehe Frontend-Dokumentation, Abschnitt 5.7.7.


#### 6.5.2 Such-, Sortier- und Filterfunktionen

Die Such-, Sortier- und Filterfunktionen werden mithilfe von JavaScript auf Grundlage der bereits vom Backend abgerufenen Daten umgesetzt.

| Bereich | Funktionen |
|---|---|
| Aktienübersicht | Suche und Sortierung |
| Portfolioübersicht | Suche, Sortierung und Filterung |
| Transaktionshistorie | Suche, Sortierung und Filterung |

Die verfügbaren Such-, Sortier- und Filterkriterien entsprechen den Festlegungen der Anforderungsanalyse. Bei einer automatischen Aktualisierung der Daten bleiben die aktuell ausgewählten Such-, Sortier- und Filtereinstellungen erhalten.


#### 6.5.3 Formulare und Bestätigungen

Für Benutzereingaben werden HTML-Formulare verwendet. JavaScript übernimmt die Verarbeitung der Eingaben und die Übermittlung an die entsprechenden Frontend-Datenrouten.

| Benutzerinteraktion | Technische Umsetzung |
|---|---|
| Registrierung | Formular auf separater Seite |
| Anmeldung | Formular auf separater Seite |
| Aktienkauf | Eingabeformular auf separater Seite mit Bestätigung |
| Aktienverkauf | Eingabeformular auf separater Seite mit Bestätigung |
| Ausgabe hinzufügen | Dialogfenster mit Eingabefeldern |
| Ausgabe bearbeiten | Dialogfenster mit vorausgefüllten Eingabefeldern |
| Ausgabe löschen | Bestätigungsdialog |
| Namen ändern | Eingabefeld mit Bestätigungsbutton |
| Passwort ändern | Formular mit drei Passwortfeldern |
| Benutzerkonto löschen | Bestätigungsdialog mit Passworteingabe |
| Abmeldung | Bestätigungsdialog |

Die Eingaben werden vor dem Absenden entsprechend den in der Anforderungsanalyse definierten Validierungsregeln überprüft. Die abschließende Validierung erfolgt unabhängig davon im Backend. Während eine Anfrage verarbeitet wird, wird der entsprechende Button vorübergehend deaktiviert, um versehentliche Mehrfachanfragen zu vermeiden. Bei erfolgreichen Aktionen erhält der Benutzer eine entsprechende Rückmeldung. Fehler werden anhand der vom Backend zurückgegebenen Fehlercodes verarbeitet. Bei Fehlern einzelner Eingabefelder werden die entsprechenden Meldungen möglichst unmittelbar am betroffenen Eingabefeld angezeigt.


#### 6.5.4 Diagramme

Die grafische Darstellung historischer Daten erfolgt mithilfe von Chart.js.

| Diagramm | Darstellungsform | Datenquelle |
|---|---|---|
| Historische Portfolioentwicklung | Liniendiagramm | PortfolioHistoryResponse |
| Absolute Aktienkursentwicklung | Liniendiagramm | StockHistoryResponse.price |
| Prozentuale Aktienkursentwicklung | Liniendiagramm | StockHistoryResponse.performance_percentage |
| Deckungsgrad | Fortschrittsbalken | DashboardResponse.coverage_ratio |

Der Fortschrittsbalken für den Deckungsgrad wird mithilfe von HTML und CSS umgesetzt. 
Bei fehlenden historischen Daten wird anstelle eines leeren Diagramms ein entsprechender Hinweis dargestellt. Bei der Aktualisierung historischer Daten werden die vorhandenen Diagramme aktualisiert, ohne die gesamte Seite neu zu laden.


#### 6.5.5 Darstellung von Werten

Für die Darstellung von Zahlen, Geldbeträgen und Datumsangaben wird ein einheitliches deutsches Format verwendet.

| Information | Darstellungsformat | Beispiel |
|---|---|---|
| Geldbetrag | Zwei Nachkommastellen und Eurozeichen | 1.234,56 € |
| Prozentwert | Zwei Nachkommastellen und Prozentzeichen | 12,50 % |
| Positiver Gewinn | Vorangestelltes Pluszeichen | +150,00 € |
| Verlust | Vorangestelltes Minuszeichen | -150,00 € |
| Datum | TT.MM.JJJJ | 15.11.2026 |
| Datum und Uhrzeit | TT.MM.JJJJ, HH:MM Uhr | 15.11.2026, 17:30 Uhr |
| Fehlender Wert | Platzhalter | – |

Positive Gewinne und Kursveränderungen werden grün, negative Werte rot und neutrale Werte in der normalen Textfarbe dargestellt. Fehlende oder nicht verfügbare Werte werden nicht als 0 dargestellt. Veraltete Aktien- oder Dividendeninformationen werden durch entsprechende Hinweise gekennzeichnet.


### 6.6 Wiederverwendbare Frontend-Komponenten

Zur Vermeidung redundanter Implementierungen werden gemeinsame HTML-Vorlagen, CSS-Dateien und JavaScript-Funktionen verwendet.

| Komponente | Verantwortlichkeit |
|---|---|
| Basisvorlage | Gemeinsamer Aufbau der HTML-Seiten |
| Hauptnavigation | Navigation zwischen den Hauptbereichen |
| Portfolio-Navigation | Navigation innerhalb des Portfoliobereichs |
| Bestätigungsdialog | Bestätigung kritischer Benutzeraktionen |
| Ladeanzeige | Anzeige während laufender Anfragen |
| Fehlermeldung | Einheitliche Darstellung von Fehlermeldungen |
| Erfolgsmeldung | Rückmeldung nach erfolgreichen Aktionen |
| Formatierungsfunktionen | Einheitliche Darstellung von Zahlen und Datumsangaben |
| Authentifizierungsfunktionen | Verwaltung und Übermittlung des JWT-Tokens |
| Anfragefunktionen | Einheitliche HTTP-Anfragen an die Frontend-Datenrouten |
| Aktualisierungsdienst (`createPoller`, `common.js`) | Periodische Abfragen ohne überlappende Anfragen, Beenden bei `pagehide`, Neustart nach Wiederherstellung (Ergänzung 30.11.2026) |
| Hilfsfunktionen für DOM und Tabellen (`el`, `cell`, `compareNullable`, `common.js`) | Erzeugen von Elementen ohne `innerHTML`, Sortierung mit unbekannten Werten am Ende (Ergänzung 30.11.2026) |

Die gemeinsame HTML-Basisvorlage wird mithilfe von Jinja2 als base.html definiert. Die einzelnen HTML-Seiten erweitern diese Basisvorlage um ihre individuellen Inhalte. Gemeinsam verwendete CSS- und JavaScript-Dateien werden zentral bereitgestellt. Seitenspezifische Funktionen werden getrennt von den gemeinsam verwendeten Funktionen organisiert. Dadurch können Änderungen an gemeinsam verwendeten Komponenten zentral vorgenommen werden, ohne sämtliche HTML-Seiten einzeln bearbeiten zu müssen.

### 6.7 Navigationsdiagramm

Das Navigationsdiagramm stellt die Seitenstruktur des Frontends und die Navigationsmöglichkeiten innerhalb der Anwendung dar.

```mermaid
flowchart TD

    Login["Anmeldung"]
    Register["Registrierung"]

    Navigation["Hauptnavigation"]

    Dashboard["Dashboard"]
    Stocks["Aktienübersicht"]
    Portfolio["Portfolioübersicht"]
    Settings["Einstellungen"]

    Buy["Aktien kaufen"]
    Sell["Aktien verkaufen"]
    Dividends["Dividendenübersicht"]
    Transactions["Transaktionsübersicht"]

    Login --> Register
    Register --> Login

    Login -->|Erfolgreiche Anmeldung| Dashboard
    Register -->|Erfolgreiche Registrierung| Dashboard

    Dashboard --- Navigation

    Navigation --- Stocks
    Navigation --- Portfolio
    Navigation --- Settings

    Stocks --> Buy
    Buy -->|Zurück| Stocks

    Portfolio --> Sell
    Sell -->|Zurück| Portfolio

    Portfolio <--> Dividends
    Portfolio <--> Transactions
    Dividends <--> Transactions

    Navigation -->|Abmelden| Login

    %% Farbgestaltung
    classDef frontend fill:#dfeafa,stroke:#648bb9,color:#222

    class Login,Register,Navigation,Dashboard,Stocks,Portfolio,Settings,Buy,Sell,Dividends,Transactions frontend
```

Die Hauptnavigation steht auf allen geschützten Seiten zur Verfügung. Innerhalb des Portfoliobereichs ermöglicht eine zusätzliche Navigation den Wechsel zwischen Portfolioübersicht, Dividendenübersicht und Transaktionsübersicht.

Nicht angemeldete Benutzer werden beim Zugriff auf geschützte Seiten zur Anmeldung weitergeleitet.

## 7. Technische Abläufe

Die technischen Abläufe beschreiben das Zusammenspiel der zuvor definierten Klassen, Methoden, API-Endpunkte und Frontend-Komponenten. Dabei wird insbesondere die Reihenfolge der Verarbeitungsschritte sowie der Zeitpunkt der dauerhaften Datenspeicherung festgelegt.

Bei sämtlichen geschützten Anfragen erfolgt vor der fachlichen Verarbeitung die Überprüfung der Benutzersitzung. Die übermittelten Anfragedaten werden entsprechend den definierten Pydantic-Modellen validiert. Die Fehlerbehandlung erfolgt entsprechend Kapitel 5.5.


### 7.1 Start und Beenden der Anwendung

**Start des Backends**

| Schritt | Aktion |
|---|---|
| 1 | Konfiguration aus config.json laden. |
| 2 | Datenbankverbindung herstellen. |
| 3 | Fehlende Datenbanktabellen erstellen. |
| 4 | API-Endpunkte initialisieren. |
| 5 | Scheduler.start() aufrufen. |
| 6 | Erste Aktualisierung der Aktieninformationen durchführen. |
| 7 | Verpasste historische Speicherungen des aktuellen Tages überprüfen und gegebenenfalls nachholen. |
| 8 | Regelmäßige Hintergrundaufgaben ausführen und API-Anfragen entgegennehmen. |

Schlägt die erste Aktualisierung der Aktieninformationen fehl, werden bereits vorhandene gespeicherte Daten verwendet. Das Backend bleibt weiterhin verfügbar.

**Technische Umsetzung des Anwendungslebenszyklus**

Der Lebenszyklus des Backends wird mithilfe der
lifespan-Funktion von FastAPI verwaltet. Beim Start der Anwendung wird die Datenbank durch
init_db() initialisiert. Beim Beenden der Anwendung werden die verfügbaren
Datenbankverbindungen des SQLAlchemy-Verbindungspools
durch engine.dispose() freigegeben.

Die zeitgesteuerten Hintergrundaufgaben werden
im weiteren Verlauf der Implementierung in den
Anwendungslebenszyklus integriert.

**Start des Frontends**

| Schritt | Aktion |
|---|---|
| 1 | Konfiguration laden. |
| 2 | APIClient mit der Backend-Adresse initialisieren. |
| 3 | HTML-Vorlagen und statische Dateien bereitstellen. |
| 4 | Frontend-Routen bereitstellen. |
| 5 | Beim Aufruf durch den Benutzer die vorhandene Benutzersitzung überprüfen. |
| 6 | Login-Seite oder Dashboard anzeigen. |

**Beenden der Anwendung**

Beim Beenden des Backends wird der Scheduler gestoppt. Laufende Hintergrundaufgaben werden kontrolliert beendet und vorhandene Datenbankverbindungen geschlossen. Eine zusätzliche Speicherung sämtlicher Spielstände ist nicht erforderlich, da Änderungen bereits während der Nutzung dauerhaft gespeichert werden.

**Aktivitätsdiagramm – Start und Beenden der Anwendung**

```mermaid
flowchart TD

    Start([Start der Anwendung])

    subgraph Backend
        B1[Konfiguration laden]
        B2[Datenbankverbindung herstellen]
        B3[Fehlende Tabellen erstellen]
        B4[Backend-API initialisieren]
        B5[Aktiendaten aktualisieren]
        B6{Aktualisierung erfolgreich?}
        B7[Gespeicherte Daten verwenden]
        B8[Verpasste Speicherzeitpunkte prüfen]
        B9[Scheduler starten]
        B10[Backend betriebsbereit]

        B1 --> B2 --> B3 --> B4 --> B5 --> B6
        B6 -->|Ja| B8
        B6 -->|Nein| B7 --> B8
        B8 --> B9 --> B10
    end

    subgraph Frontend
        F1[Konfiguration laden]
        F2[APIClient initialisieren]
        F3[Templates und Routen bereitstellen]
        F4[Frontend betriebsbereit]

        F1 --> F2 --> F3 --> F4
    end

    Start --> B1
    Start --> F1

    B10 --> Ready[Anwendung betriebsbereit]
    F4 --> Ready

    Ready --> Stop([Anwendung beenden])

    Stop --> B11[Scheduler stoppen]
    B11 --> B12[Datenbankverbindungen schließen]

    Stop --> F5[Frontend beenden]

    B12 --> End([Ende])
    F5 --> End

    %% Farbgestaltung
    classDef frontend fill:#dfeafa,stroke:#648bb9,color:#222
    classDef backend fill:#e4f1e5,stroke:#65926b,color:#222
    classDef database fill:#fff0dc,stroke:#c48d46,color:#222
    classDef neutral fill:#eeeeee,stroke:#888888,color:#222

    class F1,F2,F3,F4,F5 frontend
    class B1,B4,B5,B6,B7,B8,B9,B10,B11 backend
    class B2,B3,B12 database
    class Start,Ready,Stop,End neutral

    style Backend fill:none,stroke:#65926b
    style Frontend fill:none,stroke:#648bb9
```

Das Frontend und Backend werden unabhängig voneinander gestartet und beendet. Bei einer fehlgeschlagenen Aktualisierung bleiben bereits gespeicherte Aktieninformationen verfügbar.


### 7.2 Benutzerverwaltung

#### 7.2.1 Registrierung

| Schritt | Methode beziehungsweise Aktion |
|---|---|
| 1 | RegisterRequest an das Backend übermitteln. |
| 2 | UserService.register_user() aufrufen. |
| 3 | Eingaben und Eindeutigkeit des Benutzernamens überprüfen. |
| 4 | Passwort mithilfe von _hash_password() hashen. |
| 5 | Neuen Benutzer anlegen. |
| 6 | BankService.initialize_balance() aufrufen. |
| 7 | PortfolioService.save_portfolio_history() mit INITIAL aufrufen. |
| 8 | UserService._create_session() aufrufen. |
| 9 | JWT-Token mithilfe von _create_access_token() erstellen. |
| 10 | Datenbanktransaktion abschließen. |
| 11 | TokenResponse an das Frontend zurückgeben. |
| 12 | JWT-Token speichern und Dashboard öffnen. |

Die Erstellung des Benutzerkontos, die Initialisierung des Guthabens, die Speicherung des ersten historischen Portfoliowerts und die Erstellung der Benutzersitzung erfolgen innerhalb einer gemeinsamen Datenbanktransaktion.

Der JWT-Token wird vor dem endgültigen Abschluss der Datenbanktransaktion erstellt, jedoch erst nach erfolgreicher Speicherung an das Frontend zurückgegeben.

**Aktivitätsdiagramm – Registrierung**

```mermaid
flowchart TD

    Start([Registrierung starten])
    Input[Registrierungsdaten eingeben]
    Validate{Eingaben gültig?}
    Username{Benutzername verfügbar?}

    Error1[Fehlermeldung anzeigen]
    Error2[Benutzername bereits vergeben]

    Hash[Passwort hashen]
    User[Benutzer erstellen]
    Balance[Startkapital von 13.000 Euro zuweisen]
    History[Initialen Portfoliowert speichern]
    Session[Benutzersitzung erstellen]
    Token[JWT erzeugen]
    Save[Änderungen gemeinsam speichern]
    Storage[JWT im sessionStorage speichern]
    Dashboard([Dashboard anzeigen])

    Start --> Input --> Validate

    Validate -->|Nein| Error1 --> Input
    Validate -->|Ja| Username

    Username -->|Nein| Error2 --> Input
    Username -->|Ja| Hash

    Hash --> User --> Balance --> History
    History --> Session --> Token --> Save
    Save --> Storage --> Dashboard

    %% Farbgestaltung
    classDef frontend fill:#dfeafa,stroke:#648bb9,color:#222
    classDef backend fill:#e4f1e5,stroke:#65926b,color:#222
    classDef database fill:#fff0dc,stroke:#c48d46,color:#222
    classDef error fill:#fce3e3,stroke:#bf6565,color:#222

    class Start,Input,Storage,Dashboard frontend
    class Validate,Username,Hash,Balance,Token backend
    class User,History,Session,Save database
    class Error1,Error2 error
```

**Sequenzdiagramm – Registrierung**

```mermaid
sequenceDiagram
    actor U as Benutzer
    participant F as Frontend
    participant A as Backend-API
    participant US as UserService
    participant BS as BankService
    participant PS as PortfolioService
    participant DB as SQLite

    U->>F: Registrierungsdaten eingeben
    F->>A: POST /api/v1/auth/register
    A->>US: register_user()

    US->>US: Eingaben prüfen
    US->>DB: Benutzername überprüfen

    alt Registrierung möglich
        US->>US: Passwort hashen
        US->>DB: Benutzer anlegen

        US->>BS: initialize_balance()
        BS->>DB: Startkapital zuweisen
        BS-->>US: Initialisierung abgeschlossen

        US->>PS: save_portfolio_history()
        PS->>DB: Initialen Portfoliowert anlegen
        PS-->>US: Historieneintrag erstellt

        US->>DB: Benutzersitzung anlegen
        US->>US: JWT erzeugen
        US->>DB: Änderungen gemeinsam speichern

        US-->>A: JWT
        A-->>F: HTTP 201 + TokenResponse
        F->>F: JWT im sessionStorage speichern
        F-->>U: Dashboard anzeigen

    else Registrierung nicht möglich
        US-->>A: Validierungsfehler
        A-->>F: Fehlermeldung
        F-->>U: Fehler anzeigen
    end
```

Die Registrierung umfasst die Erstellung des Benutzerkontos, die Initialisierung des Guthabens und der Portfoliohistorie sowie die automatische Anmeldung.


#### 7.2.2 Anmeldung

| Schritt | Methode beziehungsweise Aktion |
|---|---|
| 1 | LoginRequest an das Backend übermitteln. |
| 2 | UserService.login_user() aufrufen. |
| 3 | Benutzer anhand des Benutzernamens ermitteln. |
| 4 | Passwort mithilfe von _verify_password() überprüfen. |
| 5 | Benutzersitzung mithilfe von _create_session() erstellen. |
| 6 | JWT-Token mithilfe von _create_access_token() erstellen. |
| 7 | Benutzersitzung dauerhaft speichern. |
| 8 | TokenResponse an das Frontend zurückgeben. |
| 9 | JWT-Token speichern und Dashboard öffnen. |
| 10 | Aktuelle benutzerspezifische Daten abrufen. |

Bei der Anmeldung wird kein zusätzlicher externer Kursabruf ausgelöst. Die Berechnung der aktuellen Kennzahlen erfolgt auf Grundlage der zentral aktualisierten Aktieninformationen.


#### 7.2.3 Abmeldung

| Schritt | Methode beziehungsweise Aktion |
|---|---|
| 1 | Benutzer bestätigt die Abmeldung. |
| 2 | Frontend übermittelt die Abmeldeanfrage einschließlich des JWT-Tokens. |
| 3 | UserService.logout_user() aufrufen. |
| 4 | Aktuelle Benutzersitzung aus der Datenbank löschen. |
| 5 | Änderung dauerhaft speichern. |
| 6 | HTTP-Statuscode 204 zurückgeben. |
| 7 | JWT-Token im Frontend entfernen. |
| 8 | Login-Seite öffnen. |

**Aktivitätsdiagramm – Anmeldung und Abmeldung**

```mermaid
flowchart TD

    Start([Anmeldung starten])
    Input[Benutzername und Passwort eingeben]
    Search[Benutzerdaten abrufen]
    Check{Anmeldedaten korrekt?}
    Error[Fehlermeldung anzeigen]

    Session[Benutzersitzung erstellen]
    Token[JWT erzeugen]
    Save[Sitzung speichern]
    Storage[JWT im sessionStorage speichern]
    Dashboard[Dashboard anzeigen]

    Logout[Abmeldung auswählen]
    Confirm{Abmeldung bestätigen?}
    Delete[Benutzersitzung löschen]
    Clear[JWT entfernen]
    End([Anmeldeseite anzeigen])

    Start --> Input --> Search --> Check

    Check -->|Nein| Error --> Input
    Check -->|Ja| Session

    Session --> Token --> Save --> Storage --> Dashboard

    Dashboard --> Logout --> Confirm
    Confirm -->|Nein| Dashboard
    Confirm -->|Ja| Delete --> Clear --> End

    %% Farbgestaltung
    classDef frontend fill:#dfeafa,stroke:#648bb9,color:#222
    classDef backend fill:#e4f1e5,stroke:#65926b,color:#222
    classDef database fill:#fff0dc,stroke:#c48d46,color:#222
    classDef error fill:#fce3e3,stroke:#bf6565,color:#222

    class Start,Input,Storage,Dashboard,Logout,Confirm,Clear,End frontend
    class Check,Token backend
    class Search,Session,Save,Delete database
    class Error error
```


#### 7.2.4 Passwortänderung

| Schritt | Methode beziehungsweise Aktion |
|---|---|
| 1 | ChangePasswordRequest an das Backend übermitteln. |
| 2 | UserService.change_password() aufrufen. |
| 3 | Aktuelles Passwort mithilfe von _verify_password() überprüfen. |
| 4 | Neues Passwort und Passwortbestätigung validieren. |
| 5 | Neuen Passwort-Hash mithilfe von _hash_password() erstellen. |
| 6 | Passwort-Hash des Benutzers aktualisieren. |
| 7 | Andere Benutzersitzungen mithilfe von _delete_other_sessions() löschen. |
| 8 | Änderungen innerhalb einer gemeinsamen Datenbanktransaktion speichern. |
| 9 | HTTP-Statuscode 204 zurückgeben. |
| 10 | Erfolgsmeldung anzeigen. |

Die aktuell verwendete Benutzersitzung bleibt bestehen.


#### 7.2.5 Kontolöschung

| Schritt | Methode beziehungsweise Aktion |
|---|---|
| 1 | Benutzer bestätigt die Kontolöschung durch Passworteingabe. |
| 2 | DeleteUserRequest an das Backend übermitteln. |
| 3 | UserService.delete_user() aufrufen. |
| 4 | Passwort mithilfe von _verify_password() überprüfen. |
| 5 | Benutzerkonto einschließlich sämtlicher zugehöriger Datensätze löschen. |
| 6 | Datenbanktransaktion abschließen. |
| 7 | HTTP-Statuscode 204 zurückgeben. |
| 8 | JWT-Token im Frontend entfernen. |
| 9 | Login-Seite öffnen. |

Die Löschung erfolgt entsprechend den in Kapitel 4.4 definierten Beziehungen und Löschregeln. Zentral gespeicherte Aktieninformationen und historische Aktienkurse bleiben erhalten.

**Aktivitätsdiagramm – Kontoverwaltung**

```mermaid
flowchart TD

    Start([Einstellungen öffnen])
    Select{Aktion auswählen}

    Name[Neuen Namen eingeben]
    NameCheck{Name gültig?}
    NameSave[Namen speichern]

    Password[Altes und neues Passwort eingeben]
    PasswordCheck{Passwortangaben gültig?}
    Hash[Neues Passwort hashen]
    PasswordSave[Passwort speichern und andere Sitzungen löschen]

    Delete[Kontolöschung bestätigen und Passwort eingeben]
    DeleteCheck{Passwort korrekt?}
    DeleteData[Benutzer und zugehörige Daten löschen]
    Clear[JWT entfernen]

    Error[Fehlermeldung anzeigen]
    Success[Erfolgsmeldung anzeigen]
    End([Anmeldeseite anzeigen])

    Start --> Select

    Select -->|Name ändern| Name
    Name --> NameCheck
    NameCheck -->|Ja| NameSave --> Success
    NameCheck -->|Nein| Error

    Select -->|Passwort ändern| Password
    Password --> PasswordCheck
    PasswordCheck -->|Ja| Hash --> PasswordSave --> Success
    PasswordCheck -->|Nein| Error

    Select -->|Konto löschen| Delete
    Delete --> DeleteCheck
    DeleteCheck -->|Ja| DeleteData --> Clear --> End
    DeleteCheck -->|Nein| Error

    Error --> Select
    Success --> Select

    %% Farbgestaltung
    classDef frontend fill:#dfeafa,stroke:#648bb9,color:#222
    classDef backend fill:#e4f1e5,stroke:#65926b,color:#222
    classDef database fill:#fff0dc,stroke:#c48d46,color:#222
    classDef error fill:#fce3e3,stroke:#bf6565,color:#222

    class Start,Select,Name,Password,Delete,Clear,Success,End frontend
    class NameCheck,PasswordCheck,Hash,DeleteCheck backend
    class NameSave,PasswordSave,DeleteData database
    class Error error
```


### 7.3 Aktualisierung der Aktieninformationen

Die Aktualisierung der Aktieninformationen erfolgt unabhängig von der Anzahl angemeldeter Benutzer durch den Scheduler.

| Schritt | Methode beziehungsweise Aktion |
|---|---|
| 1 | Scheduler._update_stock_data() aufrufen. |
| 2 | Datenbanksitzung für die Hintergrundaufgabe erstellen. |
| 3 | StockService.update_stock_data() aufrufen. |
| 4 | Externe Aktieninformationen mithilfe von _fetch_stock_data() abrufen. |
| 5 | Abgerufene Daten mithilfe von _parse_stock_data() aufbereiten. |
| 6 | Aufbereitete Daten mithilfe von _validate_stock_data() überprüfen. |
| 7 | Gültige Aktieninformationen mithilfe von _save_stock_data() aktualisieren. |
| 8 | Aktualitätsstatus und Zeitpunkte der erfolgreichen Abrufe aktualisieren. |
| 9 | Änderungen dauerhaft speichern. |
| 10 | Datenbanksitzung schließen. |

Bei einem fehlgeschlagenen Datenabruf bleiben die zuletzt erfolgreich gespeicherten Informationen erhalten. Der Aktualitätsstatus der betroffenen Aktien wird entsprechend angepasst. Die Verarbeitung der übrigen Aktien wird fortgesetzt, sofern für diese gültige Informationen vorliegen. Die Aktualisierung der Kursdaten und der Dividendeninformationen wird hinsichtlich ihrer Gültigkeit getrennt betrachtet.

**Datenflussdiagramm – Aktualisierung der Aktieninformationen**

```mermaid
flowchart TD

    Scheduler["Scheduler<br/>Alle 20 Sekunden"]
    TraderFox["TraderFox<br/>Externe Datenquelle"]

    Fetch["StockService<br/>Aktiendaten abrufen"]
    Parse["Aktiendaten aufbereiten"]
    Validate{"Aktienkurs gültig?"}

    Update["Aktienkurs und Zeitstempel aktualisieren"]
    Error["Bisherigen Aktienkurs beibehalten<br/>Aktualisierung als fehlgeschlagen markieren"]

    Database[("SQLite<br/>stocks")]

    API["Backend-API<br/>Aktieninformationen bereitstellen"]
    Client["Frontend / APIClient"]
    Browser["Aktieninformationen anzeigen"]

    Scheduler --> Fetch
    TraderFox -->|Aktieninformationen| Fetch
    Fetch --> Parse --> Validate

    Validate -->|Ja| Update
    Validate -->|Nein| Error

    Update --> Database
    Error --> Database

    Database -->|Gespeicherte Aktieninformationen| API
    API -->|JSON| Client
    Client --> Browser

    %% Farbgestaltung
    classDef frontend fill:#dfeafa,stroke:#648bb9,color:#222
    classDef backend fill:#e4f1e5,stroke:#65926b,color:#222
    classDef database fill:#fff0dc,stroke:#c48d46,color:#222
    classDef external fill:#eee4fa,stroke:#9674bd,color:#222
    classDef error fill:#fce3e3,stroke:#bf6565,color:#222

    class Scheduler,Fetch,Parse,Validate,Update,API backend
    class Client,Browser frontend
    class Database database
    class TraderFox external
    class Error error
```

Die Aktualisierung erfolgt unabhängig von den Benutzeranfragen. Das Frontend erhält die zuletzt gespeicherten Aktieninformationen über die Backend-API. Fehlgeschlagene Aktualisierungen werden je Aktie berücksichtigt. Kurs- und Dividendeninformationen werden unabhängig voneinander geprüft und aktualisiert.


### 7.4 Aktienhandel

Aktienkäufe und Aktienverkäufe werden durch den PortfolioService koordiniert. Die hierfür benötigten Aktieninformationen werden durch den StockService bereitgestellt. Änderungen des virtuellen Guthabens erfolgen durch den BankService. Sämtliche fachlichen Änderungen eines Handelsvorgangs erfolgen innerhalb einer gemeinsamen Datenbanktransaktion.


#### 7.4.1 Aktienkauf

| Schritt | Methode beziehungsweise Aktion |
|---|---|
| 1 | Benutzer öffnet die Kaufseite einer ausgewählten Aktie. |
| 2 | Aktieninformationen mithilfe von StockService.get_stock() abrufen. |
| 3 | Verfügbares Guthaben mithilfe von BankService.get_balance() abrufen. |
| 4 | Maximal kaufbare Aktienanzahl mithilfe von PortfolioService.get_max_buyable_quantity() ermitteln. |
| 5 | Benutzer gibt die gewünschte Aktienanzahl ein und bestätigt den Kauf. |
| 6 | BuyStockRequest an das Backend übermitteln. |
| 7 | PortfolioService.buy_stock() aufrufen. |
| 8 | Aktienanzahl mithilfe von _validate_quantity() überprüfen. |
| 9 | Aktuellen Aktienkurs mithilfe von _verify_stock_price() abrufen und überprüfen. |
| 10 | Gesamtbetrag mithilfe von _calculate_transaction_amount() berechnen. |
| 11 | Verfügbares Guthaben mithilfe von BankService.has_sufficient_balance() überprüfen. |
| 12 | Gesamtbetrag mithilfe von BankService.debit_balance() abbuchen. |
| 13 | Neue Kaufposition mithilfe von _create_position() erstellen. |
| 14 | Kauftransaktion mithilfe von _create_transaction() mit BUY erstellen. |
| 15 | Historischen Portfoliowert mithilfe von save_portfolio_history() mit BUY speichern, sofern die Voraussetzungen erfüllt sind. |
| 16 | Datenbanktransaktion abschließen. |
| 17 | TransactionResponse an das Frontend zurückgeben. |
| 18 | Kaufbestätigung anzeigen. |

**Aktivitätsdiagramm – Aktienkauf**

```mermaid
flowchart TD

    Start([Aktienkauf starten])
    Select[Aktie auswählen]
    Info[Kaufpreis und maximal kaufbare Stückzahl anzeigen]
    Input[Stückzahl eingeben]
    Confirm{Kauf bestätigen?}

    Validate{Stückzahl gültig?}
    Refresh[Aktuellen Aktienkurs abrufen]
    Available{Aktueller Kurs verfügbar?}
    Price{Kurs unverändert?}
    NewPrice[Neuen Kaufpreis anzeigen]

    Amount[Kaufbetrag berechnen]
    Balance{Ausreichend Guthaben?}

    Debit[Guthaben reduzieren]
    Position[Neue Kaufposition erstellen]
    Transaction[Kauftransaktion erstellen]

    History{Portfoliowert aktuell berechenbar?}
    SaveHistory[Portfoliowert speichern]
    Save[Änderungen gemeinsam speichern]

    Error[Fehlermeldung anzeigen]
    Success([Erfolgreichen Kauf anzeigen])
    Cancel([Kauf abbrechen])

    Start --> Select --> Info --> Input --> Confirm

    Confirm -->|Nein| Cancel
    Confirm -->|Ja| Validate

    Validate -->|Nein| Error
    Validate -->|Ja| Refresh --> Available

    Available -->|Nein| Error
    Available -->|Ja| Price

    Price -->|Nein| NewPrice --> Input
    Price -->|Ja| Amount --> Balance

    Balance -->|Nein| Error
    Balance -->|Ja| Debit --> Position --> Transaction

    Transaction --> History
    History -->|Ja| SaveHistory --> Save
    History -->|Nein| Save

    Save --> Success
    Error --> Input

    %% Farbgestaltung
    classDef frontend fill:#dfeafa,stroke:#648bb9,color:#222
    classDef backend fill:#e4f1e5,stroke:#65926b,color:#222
    classDef database fill:#fff0dc,stroke:#c48d46,color:#222
    classDef error fill:#fce3e3,stroke:#bf6565,color:#222

    class Start,Select,Info,Input,Confirm,NewPrice,Success,Cancel frontend
    class Validate,Refresh,Available,Price,Amount,Balance,History backend
    class Debit,Position,Transaction,SaveHistory,Save database
    class Error error
```

**Sequenzdiagramm – Aktienkauf**

```mermaid
sequenceDiagram
    actor U as Benutzer
    participant F as Frontend
    participant A as Backend-API
    participant PS as PortfolioService
    participant SS as StockService
    participant BS as BankService
    participant T as TraderFox
    participant DB as SQLite

    U->>F: Aktienkauf bestätigen
    F->>A: POST /api/v1/portfolio/buy
    A->>A: Benutzersitzung prüfen
    A->>PS: buy_stock()

    PS->>PS: Stückzahl prüfen
    PS->>SS: refresh_stock_price()
    SS->>T: Aktuellen Kurs abrufen
    T-->>SS: Aktienkurs
    SS->>DB: Aktieninformationen aktualisieren
    SS-->>PS: Aktueller Aktienkurs

    PS->>PS: Bestätigten Preis vergleichen

    alt Kurs unverändert
        PS->>PS: Kaufbetrag berechnen
        PS->>BS: has_sufficient_balance()
        BS->>DB: Guthaben abrufen
        BS-->>PS: Ergebnis

        alt Ausreichend Guthaben
            PS->>BS: debit_balance()
            BS->>DB: Guthaben reduzieren

            PS->>DB: Kaufposition anlegen
            PS->>DB: Kauftransaktion anlegen

            opt Portfoliowert aktuell berechenbar
                PS->>PS: save_portfolio_history()
                PS->>DB: Portfoliowert speichern
            end

            PS->>DB: Handelsänderungen gemeinsam speichern
            PS-->>A: Transaction
            A-->>F: HTTP 201 + TransactionResponse
            F-->>U: Erfolgreichen Kauf anzeigen

        else Nicht ausreichend Guthaben
            PS-->>A: INSUFFICIENT_BALANCE
            A-->>F: HTTP 409
            F-->>U: Fehlermeldung anzeigen
        end

    else Kurs verändert
        PS-->>A: PRICE_CHANGED
        A-->>F: HTTP 409 + neuer Preis
        F-->>U: Erneute Bestätigung erforderlich
    end
```

Der Aktienkauf wird erst nach erfolgreicher Kurs- und Guthabenprüfung durchgeführt. Die Änderungen am Guthaben, an der Kaufposition und an der Transaktionshistorie werden gemeinsam gespeichert.


#### 7.4.2 Aktienverkauf

| Schritt | Methode beziehungsweise Aktion |
|---|---|
| 1 | Benutzer öffnet die Verkaufsseite einer ausgewählten Kaufposition. |
| 2 | Kaufposition mithilfe von PortfolioService.get_position() abrufen. |
| 3 | Zugehörige Aktieninformationen mithilfe von StockService.get_stock() abrufen. |
| 4 | Maximal verkaufbare Aktienanzahl mithilfe von PortfolioService.get_max_sellable_quantity() ermitteln. |
| 5 | Benutzer gibt die gewünschte Verkaufsmenge ein und bestätigt den Verkauf. |
| 6 | SellStockRequest an das Backend übermitteln. |
| 7 | PortfolioService.sell_stock() aufrufen. |
| 8 | Kaufposition mithilfe von _get_position() abrufen und Benutzerzugehörigkeit überprüfen. |
| 9 | Aktienanzahl mithilfe von _validate_quantity() und den verfügbaren Bestand überprüfen. |
| 10 | Aktuellen Aktienkurs mithilfe von _verify_stock_price() abrufen und überprüfen. |
| 11 | Verkaufserlös mithilfe von _calculate_transaction_amount() berechnen. |
| 12 | Verkaufserlös mithilfe von BankService.credit_balance() gutschreiben. |
| 13 | Verbleibenden Aktienbestand mithilfe von _reduce_position() reduzieren. |
| 14 | Verkaufstransaktion mithilfe von _create_transaction() mit SELL erstellen. |
| 15 | Historischen Portfoliowert mithilfe von save_portfolio_history() mit SELL speichern, sofern die Voraussetzungen erfüllt sind. |
| 16 | Realisierten Gewinn oder Verlust mithilfe von calculate_realized_profit_loss() und calculate_realized_profit_loss_percentage() berechnen. |
| 17 | Datenbanktransaktion abschließen. |
| 18 | TransactionResponse einschließlich des realisierten Gewinns oder Verlusts an das Frontend zurückgeben. |
| 19 | Verkaufsbestätigung anzeigen. |


**Aktivitätsdiagramm – Aktienverkauf**

```mermaid
flowchart TD

    Start([Aktienverkauf starten])
    Select[Kaufposition auswählen]
    Info[Verkaufspreis und verfügbare Stückzahl anzeigen]
    Input[Stückzahl eingeben]
    Confirm{Verkauf bestätigen?}

    Ownership{Eigene Kaufposition?}
    Quantity{Stückzahl gültig und verfügbar?}

    Refresh[Aktuellen Aktienkurs abrufen]
    Available{Aktueller Kurs verfügbar?}
    Price{Kurs unverändert?}
    NewPrice[Neuen Verkaufspreis anzeigen]

    Amount[Verkaufsbetrag berechnen]
    Credit[Guthaben erhöhen]
    Position[Verbleibende Stückzahl reduzieren]
    Transaction[Verkaufstransaktion erstellen]
    Profit[Realisierten Gewinn oder Verlust berechnen]

    History{Portfoliowert aktuell berechenbar?}
    SaveHistory[Portfoliowert speichern]
    Save[Änderungen gemeinsam speichern]

    Error[Fehlermeldung anzeigen]
    AccessError[Zugriff verweigern]
    Success([Erfolgreichen Verkauf anzeigen])
    Cancel([Verkauf abbrechen])

    Start --> Select --> Info --> Input --> Confirm

    Confirm -->|Nein| Cancel
    Confirm -->|Ja| Ownership

    Ownership -->|Nein| AccessError --> Cancel
    Ownership -->|Ja| Quantity

    Quantity -->|Nein| Error
    Quantity -->|Ja| Refresh --> Available

    Available -->|Nein| Error
    Available -->|Ja| Price

    Price -->|Nein| NewPrice --> Input
    Price -->|Ja| Amount

    Amount --> Credit --> Position --> Transaction --> Profit

    Profit --> History
    History -->|Ja| SaveHistory --> Save
    History -->|Nein| Save

    Save --> Success
    Error --> Input

    %% Farbgestaltung
    classDef frontend fill:#dfeafa,stroke:#648bb9,color:#222
    classDef backend fill:#e4f1e5,stroke:#65926b,color:#222
    classDef database fill:#fff0dc,stroke:#c48d46,color:#222
    classDef error fill:#fce3e3,stroke:#bf6565,color:#222

    class Start,Select,Info,Input,Confirm,NewPrice,Success,Cancel frontend
    class Ownership,Quantity,Refresh,Available,Price,Amount,Profit,History backend
    class Credit,Position,Transaction,SaveHistory,Save database
    class Error,AccessError error
```


#### 7.4.3 Gemeinsame Sonderfälle

| Situation | Verhalten |
|---|---|
| Aktienkurs hat sich gegenüber dem zuletzt bestätigten Kurs verändert. | Transaktion nicht durchführen, PRICE_CHANGED zurückgeben und erneute Bestätigung verlangen. |
| Virtuelles Guthaben ist nicht ausreichend. | Aktienkauf ablehnen und INSUFFICIENT_BALANCE zurückgeben. |
| Verfügbarer Aktienbestand ist nicht ausreichend. | Aktienverkauf ablehnen und INSUFFICIENT_QUANTITY zurückgeben. |
| Kein gültiger aktueller Aktienkurs verfügbar. | Transaktion ablehnen und STOCK_DATA_UNAVAILABLE zurückgeben. |
| Kaufposition gehört einem anderen Benutzer. | Zugriff verweigern und POSITION_NOT_FOUND zurückgeben. |
| Fehler während der Datenbankoperationen. | Sämtliche fachlichen Änderungen der Handelstransaktion rückgängig machen. |
| Andere nach der Transaktion gehaltene Aktie besitzt keinen gültigen aktuellen Kurs. | Handel durchführen, jedoch die historische Portfoliospeicherung auslassen. |

Die Überprüfung des verfügbaren Guthabens beziehungsweise Aktienbestands und die anschließenden Änderungen müssen gegen gleichzeitige Anfragen abgesichert werden. Dadurch wird verhindert, dass durch parallele Transaktionen ein negativer Kontostand oder ein ungültiger Aktienbestand entsteht. Bei einer erneuten Bestätigung nach einer Kursänderung wird der vollständige Handelsvorgang einschließlich der Kursüberprüfung erneut durchgeführt. Aktualisierte Kursinformationen und der Status eines fehlgeschlagenen Kursabrufs werden unabhängig vom Erfolg der eigentlichen Handelstransaktion gespeichert.


### 7.5 Historische Datenspeicherung

Die Speicherung historischer Daten erfolgt durch den Scheduler sowie bei den dafür vorgesehenen benutzerspezifischen Aktionen. Die historischen Datensätze werden unabhängig von den regelmäßig aktualisierten Aktieninformationen gespeichert.

#### 7.5.1 Historische Aktienkurse

| Schritt | Methode beziehungsweise Aktion |
|---|---|
| 1 | Scheduler erreicht einen vorgesehenen Speicherzeitpunkt. |
| 2 | Scheduler._save_stock_history() aufrufen. |
| 3 | Datenbanksitzung erstellen. |
| 4 | StockService.save_stock_price_history() aufrufen. |
| 5 | Aktualität und Gültigkeit der Aktienkurse überprüfen. |
| 6 | Mithilfe von _history_entry_exists() überprüfen, ob bereits ein Eintrag für den vorgesehenen Speicherzeitpunkt existiert. |
| 7 | Fehlende gültige historische Datensätze mithilfe von _create_history_entry() erstellen. |
| 8 | Historische Datensätze dauerhaft speichern. |
| 9 | Datenbanksitzung schließen. |

Aktien ohne gültigen aktuellen Kurs werden bei der jeweiligen Speicherung ausgelassen.


**Aktivitätsdiagramm – Historische Aktienkursspeicherung**

```mermaid
flowchart TD

    Start([Geplanter Speicherzeitpunkt erreicht])
    TradingDay{Handelstag?}
    Stocks[Aktien abrufen]
    Select[Nächste Aktie auswählen]

    Exists{Historieneintrag bereits vorhanden?}
    Current{Aktueller Aktienkurs gültig und ausreichend aktuell?}

    Save[Historischen Aktienkurs speichern]
    Skip[Speicherung überspringen]

    More{Weitere Aktien vorhanden?}
    End([Speicherung abgeschlossen])

    Start --> TradingDay

    TradingDay -->|Nein| End
    TradingDay -->|Ja| Stocks --> Select

    Select --> Exists
    Exists -->|Ja| Skip
    Exists -->|Nein| Current

    Current -->|Ja| Save
    Current -->|Nein| Skip

    Save --> More
    Skip --> More

    More -->|Ja| Select
    More -->|Nein| End

    %% Farbgestaltung
    classDef backend fill:#e4f1e5,stroke:#65926b,color:#222
    classDef database fill:#fff0dc,stroke:#c48d46,color:#222
    classDef neutral fill:#eeeeee,stroke:#888888,color:#222

    class TradingDay,Select,Exists,Current,More backend
    class Stocks,Save database
    class Start,Skip,End neutral
```

#### 7.5.2 Historische Portfoliowerte

| Schritt | Methode beziehungsweise Aktion |
|---|---|
| 1 | Scheduler erreicht den täglichen Speicherzeitpunkt. |
| 2 | Scheduler._save_portfolio_history() aufrufen. |
| 3 | PortfolioService.save_all_portfolio_histories() aufrufen. |
| 4 | Sämtliche Benutzerkonten ermitteln. |
| 5 | Für jeden Benutzer save_portfolio_history() mit DAILY aufrufen. |
| 6 | Mithilfe von _daily_history_exists() überprüfen, ob bereits eine tägliche Speicherung vorhanden ist. |
| 7 | Aktualität der benötigten Aktienkurse überprüfen. |
| 8 | Portfoliowert mithilfe von calculate_portfolio_value() berechnen. |
| 9 | Gültigen historischen Portfoliowert dauerhaft speichern. |

Die täglichen historischen Portfoliowerte werden für jeden Benutzer innerhalb einer eigenen Datenbanktransaktion gespeichert. Schlägt die Speicherung für einen Benutzer fehl, wird die Verarbeitung für die übrigen Benutzer fortgesetzt. Bei einem leeren Portfolio wird unabhängig von der Verfügbarkeit externer Kursdaten ein Portfoliowert von 0 € gespeichert. Die zusätzlichen Speicherungen bei Registrierung, Aktienkauf und Aktienverkauf erfolgen entsprechend den zuvor beschriebenen Abläufen.



**Aktivitätsdiagramm – Tägliche historische Portfoliowertspeicherung**

```mermaid
flowchart TD

    Start([Täglicher Speicherzeitpunkt erreicht])
    Users[Benutzerkonten abrufen]
    More{Weitere Benutzer vorhanden?}
    Select[Nächsten Benutzer auswählen]

    Exists{Täglicher Eintrag bereits vorhanden?}
    Positions[Offene Kaufpositionen abrufen]
    Empty{Portfolio leer?}

    Current{Alle benötigten Aktienkurse gültig und aktuell?}
    Calculate[Portfoliowert berechnen]
    Zero[Portfoliowert auf 0 Euro setzen]

    Save[Historischen Portfoliowert speichern]
    Success{Speicherung erfolgreich?}
    Rollback[Rollback und Fehler protokollieren]
    Skip[Speicherung überspringen]
    End([Speicherung abgeschlossen])

    Start --> Users --> More

    More -->|Nein| End
    More -->|Ja| Select --> Exists

    Exists -->|Ja| Skip
    Exists -->|Nein| Positions --> Empty

    Empty -->|Ja| Zero --> Save
    Empty -->|Nein| Current

    Current -->|Ja| Calculate --> Save
    Current -->|Nein| Skip

    Save --> Success
    Success -->|Ja| More
    Success -->|Nein| Rollback --> More

    Skip --> More

    %% Farbgestaltung
    classDef backend fill:#e4f1e5,stroke:#65926b,color:#222
    classDef database fill:#fff0dc,stroke:#c48d46,color:#222
    classDef neutral fill:#eeeeee,stroke:#888888,color:#222
    classDef error fill:#fce3e3,stroke:#bf6565,color:#222

    class More,Select,Exists,Empty,Current,Calculate,Zero,Success backend
    class Users,Positions,Save database
    class Start,Skip,End neutral
    class Rollback error
```


#### 7.5.3 Nachholen verpasster Speicherungen

Beim Start des Backends überprüft Scheduler._catch_up_missed_jobs(), ob vorgesehene historische Speicherungen des aktuellen Tages verpasst wurden.

Dabei gelten folgende Regeln:

- Ausschließlich verpasste Speicherungen des aktuellen Tages werden nachgeholt.
- Bei mehreren verpassten Aktienkurs-Speicherzeitpunkten wird nur der letzte vorgesehene Speicherzeitpunkt berücksichtigt.
- Bereits vorhandene historische Datensätze werden nicht erneut erstellt.
- Der tatsächliche Erfassungszeitpunkt wird gespeichert.
- Es werden keine historischen Werte auf Grundlage veralteter oder ungültiger Aktienkurse erzeugt.

Findet zum vorgesehenen historischen Speicherzeitpunkt gleichzeitig eine Aktualisierung der Aktieninformationen statt, wird zunächst deren Abschluss abgewartet. Anschließend wird überprüft, ob die für die jeweilige historische Speicherung benötigten Kursdaten gültig und aktuell sind.


### 7.6 Berechnung und Aktualisierung der Kennzahlen

Die Berechnung der Kennzahlen erfolgt bei Bedarf durch die zuständigen Serviceklassen und deren definierten Methoden und Brechnungsregeln.

| Kennzahl | Zuständige Serviceklasse | Auslöser |
|---|---|---|
| Virtuelles Guthaben | BankService | Datenabfrage, Aktienkauf, Aktienverkauf |
| Absolute und prozentuale Kursveränderung | StockService | Abfrage der Aktieninformationen |
| Dividendenrendite | StockService | Abfrage der Aktieninformationen |
| Historische Kursentwicklung | StockService | Abfrage historischer Aktienkurse |
| Aktueller Depotwert | PortfolioService | Datenabfrage, historische Speicherung |
| Nicht realisierter Gewinn oder Verlust | PortfolioService | Datenabfrage |
| Realisierter Gewinn oder Verlust | PortfolioService | Aktienverkauf, Abfrage der Transaktionshistorie |
| Erwartete Dividendeneinnahmen | DividendService | Datenabfrage |
| Monatliche Gesamtausgaben | ExpenseService | Datenabfrage |
| Deckungsgrad | DividendService | Datenabfrage |

**Zusammenspiel bei der Berechnung des Deckungsgrads**

| Schritt | Methode beziehungsweise Aktion |
|---|---|
| 1 | DividendService.calculate_coverage_ratio() aufrufen. |
| 2 | Gehaltene Aktien mithilfe des PortfolioService ermitteln. |
| 3 | Zugehörige Dividendeninformationen mithilfe des StockService abrufen. |
| 4 | Erwartete monatliche Nettodividenden mithilfe von calculate_monthly_net_dividends() berechnen. |
| 5 | Monatliche Gesamtausgaben mithilfe von ExpenseService.calculate_total_monthly_expenses() ermitteln. |
| 6 | Deckungsgrad entsprechend der definierten Berechnungsformel ermitteln. |
| 7 | Ergebnis einschließlich des Aktualitätsstatus zurückgeben. |

Abgeleitete Kennzahlen werden grundsätzlich bei Bedarf berechnet und nicht dauerhaft gespeichert. Eine Ausnahme bilden die ausdrücklich vorgesehenen historischen Portfoliowerte. Das virtuelle Guthaben und die tatsächlich gebuchten Transaktionsbeträge werden entsprechend den definierten Datenmodellen dauerhaft gespeichert.


**Datenflussdiagramm – Berechnung und Aktualisierung der Kennzahlen**

```mermaid
flowchart TD

    %% Gespeicherte Daten
    Users[("users")]
    Stocks[("stocks")]
    Positions[("portfolio_positions")]
    Transactions[("transactions")]
    Expenses[("expenses")]

    %% Serviceklassen
    Bank["BankService"]
    Portfolio["PortfolioService"]
    Dividend["DividendService"]
    Expense["ExpenseService"]

    %% Berechnete Kennzahlen
    Balance["Verfügbares Guthaben"]
    Value["Portfoliowert"]
    Profit["Nicht realisierte Gewinne und Verluste"]
    Realized["Realisierte Gewinne und Verluste"]
    Income["Netto-Dividendeneinnahmen"]
    Costs["Monatliche Gesamtausgaben"]
    Coverage["Ausgabendeckung"]

    %% Anzeige
    API["Backend-API"]
    Frontend["Frontend"]

    %% Datenfluss
    Users --> Bank --> Balance

    Stocks --> Portfolio
    Positions --> Portfolio
    Transactions --> Portfolio

    Portfolio --> Value
    Portfolio --> Profit
    Portfolio --> Realized

    Portfolio -->|Aktuelle Bestände| Dividend
    Stocks -->|Dividendeninformationen| Dividend
    Dividend --> Income

    Expenses --> Expense --> Costs

    Income --> Coverage
    Costs --> Coverage

    Balance --> API
    Value --> API
    Profit --> API
    Realized --> API
    Income --> API
    Costs --> API
    Coverage --> API

    API -->|JSON| Frontend

    %% Farbgestaltung
    classDef frontend fill:#dfeafa,stroke:#648bb9,color:#222
    classDef backend fill:#e4f1e5,stroke:#65926b,color:#222
    classDef database fill:#fff0dc,stroke:#c48d46,color:#222

    class Users,Stocks,Positions,Transactions,Expenses database
    class Bank,Portfolio,Dividend,Expense,API backend
    class Balance,Value,Profit,Realized,Income,Costs,Coverage backend
    class Frontend frontend
```

Die Kennzahlen werden bei Bedarf anhand der gespeicherten Daten berechnet und über die Backend-API an das Frontend übermittelt. Die berechneten Kennzahlen werden nicht zusätzlich dauerhaft gespeichert. Eine Ausnahme bilden die historischen Portfoliowerte.

### 7.7 Verwaltung monatlicher Ausgaben

Das Hinzufügen, Bearbeiten und Löschen monatlicher Ausgaben erfolgt durch den ExpenseService.

| Aktion | Zuständige Methode |
|---|---|
| Ausgabe hinzufügen | ExpenseService.add_expense() |
| Ausgabe bearbeiten | ExpenseService.update_expense() |
| Ausgabe löschen | ExpenseService.delete_expense() |

Die drei Aktionen besitzen einen gemeinsamen grundlegenden Ablauf.

| Schritt | Aktion |
|---|---|
| 1 | Benutzer wählt die gewünschte Aktion. |
| 2 | Frontend übermittelt die benötigten Daten an das Backend. |
| 3 | Zuständige Methode des ExpenseService aufrufen. |
| 4 | Eingabedaten und gegebenenfalls Benutzerzugehörigkeit überprüfen. |
| 5 | Ausgabe hinzufügen, bearbeiten oder löschen. |
| 6 | Änderungen dauerhaft speichern. |
| 7 | Entsprechende Antwort an das Frontend zurückgeben. |
| 8 | Aktualisierte Ausgabenübersicht abrufen. |

Der Deckungsgrad berücksichtigt bei seiner nächsten Berechnung automatisch die aktualisierten monatlichen Ausgaben. Eine direkte Kommunikation zwischen dem ExpenseService und dem DividendService ist hierfür nicht erforderlich.



**Aktivitätsdiagramm – Verwaltung monatlicher Ausgaben**

```mermaid
flowchart TD

    Start([Einstellungen öffnen])
    Load[Gespeicherte Ausgaben anzeigen]
    Select{Aktion auswählen}

    Add[Neue Ausgabe eingeben]
    Edit[Bestehende Ausgabe bearbeiten]
    Delete[Ausgabe zum Löschen auswählen]

    Owner{Ausgabe gehört dem Benutzer?}
    Action{Gewählte Aktion?}
    Validate{Eingaben gültig?}
    Unique{Ausgabenname eindeutig?}
    Confirm{Löschen bestätigen?}

    Save[Ausgabe hinzufügen oder aktualisieren]
    Remove[Ausgabe löschen]

    Error[Fehlermeldung anzeigen]

    Total[Monatliche Gesamtausgaben berechnen]
    Display[Aktualisierte Ausgaben anzeigen]
    End([Ausgabenverwaltung verlassen])

    Start --> Load --> Select

    Select -->|Hinzufügen| Add --> Validate
    Select -->|Bearbeiten| Edit --> Owner
    Select -->|Löschen| Delete --> Confirm
    Select -->|Beenden| End

    Confirm -->|Nein| Select
    Confirm -->|Ja| Owner

    Owner -->|Nein| Error
    Owner -->|Ja| Action

    Action -->|Bearbeiten| Validate
    Action -->|Löschen| Remove

    Validate -->|Nein| Error
    Validate -->|Ja| Unique

    Unique -->|Nein| Error
    Unique -->|Ja| Save

    Save --> Total
    Remove --> Total

    Total --> Display --> Select

    Error --> Select

    %% Farbgestaltung
    classDef frontend fill:#dfeafa,stroke:#648bb9,color:#222
    classDef backend fill:#e4f1e5,stroke:#65926b,color:#222
    classDef database fill:#fff0dc,stroke:#c48d46,color:#222
    classDef error fill:#fce3e3,stroke:#bf6565,color:#222

    class Start,Load,Select,Add,Edit,Delete,Confirm,Display,End frontend
    class Owner,Action,Validate,Unique,Total backend
    class Save,Remove database
    class Error error
```

Änderungen an den monatlichen Ausgaben beeinflussen die Ausgabendeckung, jedoch nicht das verfügbare Guthaben oder die historischen Portfoliowerte.

