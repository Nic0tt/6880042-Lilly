
# 5 – Frontend-Implementierung

## 1. Einleitung

Dieses Dokument beschreibt die Implementierung der
Präsentationsschicht von DividendLife.

Es baut auf den Anforderungen und den technischen
Festlegungen aus Dokument 4 – Technische Spezifikation auf.

Während die technische Spezifikation die geplante
Gesamtarchitektur und die technischen Anforderungen
beschreibt, dokumentiert dieses Dokument die konkrete
Umsetzung der Benutzeroberfläche.

## 2. Zielsetzung

Das Frontend soll eine übersichtliche, verständliche
und benutzerfreundliche Bedienung von DividendLife
ermöglichen.

Die Präsentationsschicht übernimmt insbesondere:

- Darstellung der Benutzeroberfläche
- Entgegennahme von Benutzereingaben
- Überprüfung von Eingaben
- Kommunikation mit dem Backend
- Darstellung von Aktien- und Portfoliodaten
- Visualisierung finanzieller Entwicklungen
- Verwaltung der clientseitigen Benutzersitzung
- Darstellung von Fehler- und Erfolgsmeldungen

Fachliche Berechnungen und Datenbankzugriffe erfolgen
weiterhin ausschließlich innerhalb des Backends.

## 3. Technische Grundlagen

### 3.1 Verwendete Technologien

| Technologie | Verwendung |
|---|---|
| Python | Implementierung der Frontend-Anwendung |
| FastAPI | Bereitstellung der Frontend-Routen |
| Jinja2 | Erstellung dynamischer HTML-Seiten |
| HTML | Strukturierung der Benutzeroberfläche |
| CSS | Gestaltung der Benutzeroberfläche |
| JavaScript | Interaktionen und dynamische Aktualisierungen |
| Chart.js | Darstellung von Diagrammen |
| Requests | HTTP-Kommunikation mit dem Backend |

### 3.2 Einordnung in die Gesamtarchitektur

Das Frontend bildet die Präsentationsschicht der
Drei-Schichten-Architektur.

Es wird unabhängig vom Backend gestartet und
kommuniziert ausschließlich über die vorgesehenen
HTTP-Schnittstellen mit diesem.

Das Frontend besitzt keinen direkten Zugriff auf die
SQLite-Datenbank oder die externe Datenquelle TraderFox.

### 3.3 Kommunikationsstruktur

```mermaid
flowchart LR
    U["Benutzer"]
    B["Browser<br/>HTML, CSS, JavaScript"]
    F["Frontend<br/>FastAPI und Jinja2"]
    A["APIClient<br/>Requests"]
    BE["Backend<br/>FastAPI"]
    DB[("SQLite")]

    U <--> B
    B <-->|"HTTP"| F
    F <--> A
    A <-->|"HTTP / JSON / JWT"| BE
    BE <--> DB

    classDef frontend fill:#dceeff,stroke:#3985c9,color:#17324d
    classDef backend fill:#e2f2dc,stroke:#559b50,color:#214b20
    classDef database fill:#fff0d5,stroke:#d97706,color:#482d15

    class B,F,A frontend
    class BE backend
    class DB database
```

## 4. Implementierungsreihenfolge

| Kapitel | Implementierungsbereich |
|---|---|
| 5.1 | APIClient |
| 5.2 | Frontend-Anwendung und Seitenrouten |
| 5.3 | Grundlayout und Navigation |
| 5.4 | Registrierung und Anmeldung |
| 5.5 | Dashboard |
| 5.6 | Aktienübersicht |
| 5.7 | Aktienkauf und Aktienverkauf |
| 5.8 | Portfolioübersicht |
| 5.9 | Dividendenübersicht |
| 5.10 | Transaktionshistorie |
| 5.11 | Einstellungen und Ausgabenverwaltung |
| 5.12 | Übergreifende Frontend-Tests |

## 5. Implementierung der Frontend-Komponenten

### 5.1 APIClient

#### 5.1.1 Verantwortlichkeiten

Der APIClient wird in Frontend/api_client.py implementiert. Er stellt die zentrale Kommunikationsschnittstelle zwischen Frontend und Backend dar.
Seine Verantwortlichkeiten entsprechen den Festlegungen aus Kapitel 3.4.3 der technischen Spezifikation.

#### 5.1.2 Implementierung

Die Klasse APIClient verwendet die Python-Bibliothek Requests zur Durchführung von HTTP-Anfragen. Die Backend-Adresse und die maximale Wartezeit werden standardmäßig aus config.json geladen. Der APIClient ergänzt automatisch das Präfix /api/v1.

Die öffentliche Schnittstelle besteht aus den Methoden get(), post(), put() und delete().
Die interne Methode _request() bündelt die gemeinsame HTTP-Kommunikation aller öffentlichen Methoden.

Die Methode _build_headers() erstellt die benötigten HTTP-Header und ergänzt bei Bedarf den JWT-Token.
Die Methode _handle_response() verarbeitet die
empfangenen HTTP-Antworten. JWT-Token werden für jede Anfrage einzeln übergeben und nicht dauerhaft im APIClient gespeichert.

#### 5.1.3 Fehlerbehandlung

Für die Behandlung von Kommunikationsfehlern wird
die Exception APIClientError implementiert.

| Attribut | Bedeutung |
|---|---|
| status_code | HTTP-Statuscode |
| error_code | Anwendungsspezifischer Fehlercode |
| message | Verständliche Fehlermeldung |
| field_errors | Fehler einzelner Eingabefelder |
| details | Zusätzliche Fehlerinformationen |

Die vom Backend bereitgestellten Fehlerinformationen werden für die weitere Verarbeitung im Frontend erhalten. Zusätzlich werden folgende technische Fehlercodes
innerhalb des Frontends verwendet:

| Fehlercode | Statuscode | Bedeutung |
|---|---|---|
| BACKEND_TIMEOUT | 504 | Zeitüberschreitung |
| BACKEND_UNAVAILABLE | 503 | Backend nicht erreichbar |
| COMMUNICATION_ERROR | 502 | Kommunikationsfehler |
| INVALID_BACKEND_RESPONSE | 502 | Ungültige Backend-Antwort |
| BACKEND_ERROR | Variabel | Allgemeiner Backend-Fehler |

Fehlgeschlagene Anfragen werden nicht automatisch wiederholt. Dadurch wird insbesondere verhindert, dass Handelstransaktionen durch automatische Wiederholungen mehrfach ausgelöst werden.HTTP-Weiterleitungen werden nicht automatisch verfolgt.

#### 5.1.4 Überprüfung

Die Überprüfung des APIClients erfolgt anhand der
Tests 159 bis 166. Die HTTP-Kommunikation wird mithilfe von unittest.mock simuliert. Dadurch können erfolgreiche Anfragen, Backend-Fehler und Kommunikationsprobleme unabhängig von einem laufenden Backend überprüft werden.

Die tatsächliche Kommunikation zwischen beiden
Anwendungen wird im Rahmen der Integrationstests
überprüft.


### 5.2 Frontend-Anwendung und Seitenrouten

#### 5.2.1 Frontend-Anwendung

Die eigenständige FastAPI-Anwendung wird in Frontend/main.py implementiert. Das Frontend wird standardmäßig über Port 8001 bereitgestellt. Das Backend verwendet Port 8000. Die HTML-Vorlagen befinden sich im Verzeichnis Frontend/templates.

Statische Dateien werden über die Route /static
bereitgestellt und befinden sich im Verzeichnis
Frontend/static.
Die Frontend-Anwendung verwendet Jinja2Templates
zur Erstellung der HTML-Seiten.

#### 5.2.2 Seitenrouten

| Seitenroute | HTML-Vorlage |
|---|---|
| /login | login.html |
| /register | register.html |
| /dashboard | dashboard.html |
| /stocks | stocks.html |
| /stocks/{stock_id}/buy | buy.html |
| /portfolio | portfolio.html |
| /portfolio/dividends | dividends.html |
| /portfolio/transactions | transactions.html |
| /portfolio/{position_id}/sell | sell.html |
| /settings | settings.html |

Die Startseite leitet zunächst zur Anmeldeseite weiter. Die Funktion render_page() bündelt die gemeinsame Bereitstellung der HTML-Vorlagen. An die HTML-Vorlagen werden unter anderem folgende
Informationen übergeben:

- Seitentitel
- Aktiver Navigationsbereich
- Aktiver Unternavigationsbereich, falls erforderlich
- Erforderlichkeit einer Anmeldung
- Aktien-ID oder Positions-ID, falls erforderlich

Während der Entwicklung wurde für noch nicht vorhandene HTML-Vorlagen vorläufig placeholder.html verwendet. Inzwischen existieren alle Vorlagen (siehe 5.12); die Platzhalterseite dient nur noch als Rückfall in `render_page`.

#### 5.2.3 Datenrouten

Die Frontend-Datenrouten verwenden das Präfix /data.
Die Funktion forward_data() übernimmt die gemeinsame Weiterleitung der Datenanfragen an den APIClient. Die zulässigen Endpunkte und HTTP-Methoden werden durch DATA_ROUTES und DYNAMIC_DATA_ROUTES festgelegt.
Die Funktion get_allowed_methods() überprüft, welche HTTP-Methoden für einen Endpunkt zulässig sind.
Die Funktion get_bearer_token() liest den JWT-Token aus dem Authorization-Header.
Die Funktion read_json_body() verarbeitet JSON-Anfragedaten.
Die Funktion create_error_response() erstellt einheitliche Fehlerantworten.

Die synchrone HTTP-Kommunikation des APIClients wird mithilfe von run_in_threadpool() ausgeführt.

#### 5.2.4 Ablauf einer Datenanfrage

```mermaid
sequenceDiagram
    participant B as Browser
    participant F as Frontend
    participant C as APIClient
    participant A as Backend

    B->>F: Datenanfrage mit JWT
    F->>F: Endpunkt und HTTP-Methode überprüfen
    F->>F: Bearer-Token auslesen

    alt Zulässige Anfrage
        F->>C: Anfrage weiterleiten
        C->>A: HTTP-Anfrage mit JWT
        A->>A: Authentifizierung und Verarbeitung
        A-->>C: HTTP-Antwort
        C-->>F: Daten oder APIClientError
        F-->>B: JSON-Antwort mit Statuscode
    else Unzulässige Anfrage
        F-->>B: Strukturierte Fehlerantwort
    end
```

#### 5.2.5 Sicherheitsmaßnahmen

- Ausschließlich definierte Datenrouten werden
  an das Backend weitergeleitet.
- Unzulässige HTTP-Methoden werden abgelehnt.
- Geschützte Datenrouten benötigen einen Bearer-Token.
- Die tatsächliche Gültigkeit des Tokens wird
  ausschließlich durch das Backend überprüft.
- Fehlercodes und zusätzliche Backend-Fehlerdetails
  werden an den Browser weitergegeben.
- Personenbezogene Daten werden nicht unmittelbar
  innerhalb der HTML-Vorlagen bereitgestellt.
- HTML- und Datenantworten verwenden den Header
  Cache-Control: no-store.
- Ungültige JSON-Anfragen werden abgelehnt.
- Die Frontend-Anwendung besitzt keinen direkten
  Datenbankzugriff.

#### 5.2.6 Überprüfung

Die Frontend-Anwendung wird anhand der Tests
167 bis 175 überprüft. Die Tests umfassen sämtliche Seitenrouten, die Weiterleitung der HTTP-Anfragen, die Fehlerweitergabe und die Beschränkung der zulässigen Datenrouten.

Die Backend-Kommunikation wird für diese Tests
mithilfe von unittest.mock simuliert. Die tatsächliche Kommunikation zwischen Frontend und Backend wird später durch Integrationstests überprüft.


### 5.3 Grundlayout, Navigation und CSS

#### 5.3.1 Gestaltungskonzept

Die Benutzeroberfläche von DividendLife verwendet
ein einheitliches, helles Gestaltungskonzept.

Die Gestaltung orientiert sich an einer modernen
Finanzanwendung.

Dunkelgrüne Navigationselemente werden mit hellen
Hintergründen und weißen Inhaltskarten kombiniert.

| Gestaltungselement | Farbcode |
|---|---|
| Hauptnavigation | #153e35 |
| Primäre Aktionsfarbe | #287a56 |
| Seitenhintergrund | #f3f6f4 |
| Inhaltskarten | #ffffff |
| Positive Werte | #167447 |
| Negative Werte | #b42318 |
| Sekundäre Texte | #61756b |

Positive und negative finanzielle Entwicklungen
werden zusätzlich zur numerischen Darstellung
farblich unterschieden.

#### 5.3.2 Gemeinsame HTML-Basisvorlage

Die Datei Frontend/templates/base.html definiert
die gemeinsame Grundstruktur aller HTML-Seiten.

Sie enthält:

- HTML-Grundstruktur
- Einbindung des zentralen Stylesheets
- DividendLife-Schriftzug mit Logo
- Hauptnavigation
- Abmeldebutton
- Portfolio-Unternavigation
- Seitenüberschrift
- Globalen Meldungsbereich
- Hauptinhaltsbereich
- Footer

Die einzelnen HTML-Seiten erweitern die Basisvorlage
mithilfe der Jinja2-Vererbung.

| Jinja2-Block | Verantwortlichkeit |
|---|---|
| head | Zusätzliche Ressourcen |
| page_description | Seitenspezifische Beschreibung |
| content | Individueller Seiteninhalt |
| scripts | Seitenspezifische JavaScript-Dateien |

#### 5.3.3 Vererbung der HTML-Vorlagen

```mermaid
flowchart TD
    Base["base.html"]

    Base --> Login["login.html"]
    Base --> Register["register.html"]
    Base --> Dashboard["dashboard.html"]
    Base --> Stocks["stocks.html"]
    Base --> Portfolio["portfolio.html"]
    Base --> Dividends["dividends.html"]
    Base --> Transactions["transactions.html"]
    Base --> Buy["buy.html"]
    Base --> Sell["sell.html"]
    Base --> Settings["settings.html"]

    classDef frontend fill:#dceeff,stroke:#3985c9,color:#17324d

    class Base,Login,Register,Dashboard,Stocks,Portfolio,Dividends,Transactions,Buy,Sell,Settings frontend
```

Die gemeinsame Basisvorlage verhindert die
mehrfache Implementierung identischer HTML-Strukturen.

#### 5.3.4 Navigation

Die Hauptnavigation geschützter Seiten enthält:

- Dashboard
- Aktienübersicht
- Portfolio
- Einstellungen
- Abmelden

Die jeweils aktive Seite wird optisch hervorgehoben.

Innerhalb des Portfoliobereichs wird zusätzlich
eine Unternavigation angezeigt.

Diese ermöglicht den Wechsel zwischen
Portfolioübersicht, Dividendenübersicht und
Transaktionshistorie.

Öffentliche Seiten enthalten ausschließlich
Navigationsmöglichkeiten zur Anmeldung und
Registrierung.

#### 5.3.5 Zentrales Stylesheet

Die Datei Frontend/static/css/style.css enthält
die gemeinsam verwendeten Gestaltungsregeln.

Das Stylesheet ist in folgende Bereiche unterteilt:

1. Zentrale Designvariablen
2. Allgemeine Grundlagen
3. Kopfbereich und Hauptnavigation
4. Seitenlayout
5. Portfolio-Unternavigation
6. Karten und Raster
7. Buttons
8. Formulare
9. Tabellen
10. Meldungen und Statusanzeigen
11. Diagramme und Fortschrittsanzeigen
12. Dialoge
13. Responsive Darstellung

CSS-Variablen ermöglichen die zentrale Anpassung
der verwendeten Farben, Abstände und Gestaltungselemente.

Wiederverwendbare CSS-Klassen ermöglichen ein
einheitliches Erscheinungsbild sämtlicher Seiten.

#### 5.3.6 Responsive Darstellung und Bedienbarkeit

Die Benutzeroberfläche passt sich mithilfe von
CSS-Media-Queries an unterschiedliche Bildschirmgrößen an.

Bei kleineren Bildschirmgrößen werden insbesondere
die Navigation, die Seitenabstände und die
Diagrammhöhen angepasst.

Breite Tabellen können horizontal gescrollt werden.

Zur Verbesserung der Bedienbarkeit werden
semantische HTML-Elemente, sichtbare Fokusmarkierungen,
beschriftete Navigationsbereiche und ein Sprunglink
zum Hauptinhalt verwendet.

Der globale Meldungsbereich unterstützt die Ausgabe
dynamischer Rückmeldungen über aria-live.

Eine vollständige Überprüfung der Barrierefreiheit
ist nicht Bestandteil dieses Implementierungsschritts.

#### 5.3.7 Überprüfung

Die gemeinsame Basisvorlage und das Stylesheet
werden anhand der Tests 176 bis 182 überprüft.

Die automatisierten Tests umfassen:

- Vererbung der HTML-Vorlagen
- Einbindung und Erreichbarkeit des Stylesheets
- Hauptnavigation
- Portfolio-Unternavigation
- Öffentliche Seiten
- Handelsseiten
- Allgemeine Gestaltungskomponenten

Zusätzlich erfolgt eine manuelle visuelle
Überprüfung der Benutzeroberfläche im Browser.

Die vorläufige Platzhalter-Vorlage wird im weiteren
Projektverlauf durch die individuellen HTML-Seiten
ersetzt.


### 5.4 Registrierung, Anmeldung und Sitzungsverwaltung

#### 5.4.1 HTML-Formulare

Die Anmelde- und Registrierungsformulare werden in login.html und register.html implementiert. Beide HTML-Vorlagen erweitern die gemeinsame Basisvorlage base.html.

Die Registrierungsseite enthält die Eingabefelder:
- Vor- und Nachname
- Geburtsdatum
- Benutzername
- Passwort
- Passwortbestätigung

Die Anmeldeseite enthält die Eingabefelder:
- Benutzername
- Passwort

Passwörter werden innerhalb von Passwortfeldern eingegeben. Feldbezogene Fehler werden unmittelbar unter den zugehörigen Eingabefeldern dargestellt.

#### 5.4.2 JavaScript-Komponenten

| Datei | Verantwortlichkeit |
|---|---|
| api.js | HTTP-Kommunikation und globale Meldungen |
| session.js | Verwaltung der Benutzersitzung |
| auth.js | Formularvalidierung und Formularverarbeitung |

Die Dateien api.js und session.js werden
in die gemeinsame Basisvorlage eingebunden.

Die Datei auth.js wird ausschließlich auf
der Anmelde- und Registrierungsseite geladen.

#### 5.4.3 Kommunikation mit dem Backend

Die Funktion apiRequest() sendet HTTP-Anfragen an die Frontend-Datenrouten. Geschützte Anfragen enthalten den JWT-Token im Authorization-Header.

Öffentliche Anfragen zur Registrierung und Anmeldung benötigen keinen Token.

Die Klasse FrontendAPIError speichert HTTP-Statuscodes, Fehlercodes, Feldfehler und zusätzliche Fehlerinformationen.
HTTP-204-Antworten werden als null verarbeitet.

Fehlermeldungen werden mithilfe von textContent
als Text dargestellt.

#### 5.4.4 Clientseitige Validierung

Die Eingaben werden vor dem Absenden
der Formulare überprüft.

| Funktion | Verantwortlichkeit |
|---|---|
| isValidUsername() | Prüfung des Benutzernamens |
| isValidFullName() | Prüfung des vollständigen Namens |
| isValidPassword() | Prüfung der Passwortanforderungen |
| isValidBirthDate() | Prüfung des Geburtsdatums |
| validateLogin() | Prüfung der Anmeldedaten |
| validateRegistration() | Prüfung der Registrierungsdaten |

Die clientseitige Validierung dient der Verbesserung der Benutzerfreundlichkeit. Die verbindliche Validierung erfolgt weiterhin durch das Backend. Während einer laufenden Formularanfrage wird der Absende-Button deaktiviert, um mehrfache gleichzeitige Anfragen zu vermeiden.

#### 5.4.5 Sitzungsverwaltung

Der JWT-Token und seine Ablaufzeit werden im sessionStorage gespeichert. Die Gültigkeitsdauer der Sitzung beträgt 60 Minuten. Die Gültigkeitsdauer wird nicht automatisch verlängert.

Beim Öffnen einer geschützten Seite wird das Vorhandensein einer lokal gültigen Sitzung überprüft. Fehlende oder abgelaufene Sitzungen führen zur Weiterleitung auf die Anmeldeseite.

Bei HTTP 401 wird eine geschützte Sitzung
clientseitig entfernt. Die tatsächliche Überprüfung der Identität und Berechtigungen erfolgt im Backend.

#### 5.4.6 Abmeldung

Vor der Abmeldung wird eine Bestätigung
des Benutzers eingeholt. Nach der Bestätigung wird die Abmeldeanfrage an das Backend gesendet. Während der Anfrage erscheint der Hinweis "Du wirst abgemeldet. Der Spielstand wird gespeichert ..." (Anforderungsanalyse 3.4, Ergänzung 27.11.2026). Bei einem Fehler wird er durch die Fehlermeldung ersetzt.

Bei erfolgreicher Abmeldung werden der Token und seine Ablaufzeit aus dem sessionStorage entfernt. Anschließend wird die Anmeldeseite geöffnet.

Bei einem Kommunikationsfehler wird eine
Fehlermeldung angezeigt. Die lokale Sitzung
bleibt für einen erneuten Versuch erhalten.

#### 5.4.7 Ablauf der Anmeldung

```mermaid
sequenceDiagram
    participant U as Benutzer
    participant B as Browser
    participant F as Frontend
    participant A as Backend

    U->>B: Anmeldedaten eingeben
    B->>B: Eingaben validieren

    alt Eingaben gültig
        B->>F: POST /data/auth/login
        F->>A: POST /api/v1/auth/login

        alt Anmeldung erfolgreich
            A-->>F: JWT und Ablaufzeit
            F-->>B: TokenResponse
            B->>B: Sitzung speichern
            B-->>U: Dashboard öffnen
        else Anmeldung fehlgeschlagen
            A-->>F: Fehlerantwort
            F-->>B: Fehlerantwort
            B-->>U: Fehlermeldung anzeigen
        end
    else Eingaben ungültig
        B-->>U: Feldfehler anzeigen
    end
```

#### 5.4.8 Überprüfung

Die automatisierten Tests 183 bis 189
überprüfen die HTML-Formulare, die Einbindung
der JavaScript-Dateien und die Weiterleitung
der Authentifizierungsanfragen.

Die manuellen Integrationstests 190 bis 198
überprüfen die tatsächliche Zusammenarbeit
zwischen Browser, Frontend und Backend.

Die JavaScript-Ausführung und die
clientseitige Sitzungsverwaltung werden
insbesondere durch die manuellen Tests
im Browser überprüft.


### 5.5 Dashboard

#### 5.5.1 Zielsetzung

Das Dashboard stellt die wichtigsten finanziellen
Kennzahlen des angemeldeten Benutzers dar. Es ermöglicht einen unmittelbaren Überblick über das verfügbare Guthaben, den Depotwert, die nicht realisierten Gewinne und Verluste sowie die Deckung der monatlichen Ausgaben.

Zusätzlich wird die historische Entwicklung des Portfoliowerts dargestellt.

#### 5.5.2 Aufbau der Benutzeroberfläche

Die HTML-Vorlage dashboard.html erweitert die gemeinsame Basisvorlage base.html.

Das Dashboard enthält sieben Kennzahlenkarten:

- Verfügbares Guthaben
- Investiertes Kapital (Einkaufswert der gehaltenen Aktien)
- Aktueller Depotwert
- Gewinn und Verlust in Euro und Prozent (nicht realisiert)
- Realisierter Gewinn und Verlust aus Verkäufen (Summe in Euro)
- Erwartete Dividende pro Monat (netto)
- Ausgabendeckung

Die drei Karten Investiertes Kapital, Realisierter Gewinn/Verlust und Erwartete Dividende wurden am 27.11.2026 ergänzt, weil die Aufgabenstellung (5.2) sie für das Dashboard nennt. Eine unbekannte monatliche Dividende erscheint als Gedankenstrich und nicht als 0 €.

Unterhalb der Kennzahlen wird die historische Portfolioentwicklung als Liniendiagramm argestellt. Die Kennzahlenkarten werden mithilfe eines responsiven CSS-Rasters angeordnet.

#### 5.5.3 Datenquellen

| Frontend-Datenroute | Verantwortlichkeit |
|---|---|
| GET /data/dashboard | Aktuelle finanzielle Kennzahlen |
| GET /data/portfolio/history | Historische Portfoliowerte |

Die Berechnung der Kennzahlen erfolgt ausschließlich im Backend. Das Frontend übernimmt den Abruf und die Darstellung der berechneten Ergebnisse.

#### 5.5.4 Gemeinsame Formatierungsfunktionen

Die Datei formatters.js enthält zentral
verwendbare Formatierungsfunktionen.

| Funktion | Verantwortlichkeit |
|---|---|
| toNumber() | Umwandlung numerischer API-Werte |
| formatCurrency() | Formatierung von Geldbeträgen |
| formatPercentage() | Formatierung von Prozentwerten |
| formatDateTime() | Deutsche Datums- und Zeitdarstellung |
| getValueClass() | Ermittlung der finanziellen CSS-Klasse |

Geldbeträge und Prozentwerte werden mit zwei Nachkommastellen dargestellt. Datumsangaben werden in der Zeitzone Europe/Berlin ausgegeben. Fehlende Werte werden durch einen Gedankenstrich dargestellt und nicht mit dem Wert 0 gleichgesetzt.
Die Formatierungsfunktionen dienen ausschließlich der Darstellung. Die fachlichen Berechnungen erfolgen weiterhin im Backend.

#### 5.5.5 Darstellung finanzieller Kennzahlen

Positive Gewinne werden grün und negative
Verluste rot dargestellt. Die Darstellung enthält zusätzlich das entsprechende Vorzeichen.

Der Depotwert umfasst ausschließlich den Wert der gehaltenen Aktien.
Das verfügbare Guthaben wird separat dargestellt.
Die Ausgabendeckung wird durch einen numerischen Prozentwert und einen Fortschrittsbalken angezeigt.Die Breite des Fortschrittsbalkens wird auf maximal 100 Prozent begrenzt. Prozentwerte oberhalb von 100 Prozent werden numerisch vollständig dargestellt. Wenn keine monatlichen Ausgaben erfasst wurden, wird ein entsprechender Hinweis angezeigt.

#### 5.5.6 Historische Portfolioentwicklung

Die historische Portfolioentwicklung wird mithilfe der JavaScript-Bibliothek Chart.js als Liniendiagramm dargestellt. Die historischen Portfoliowerte werden chronologisch sortiert.

Die Zeitachse basiert auf den tatsächlichen Zeitpunkten der gespeicherten Portfoliowerte. Dadurch werden zeitliche Abstände zwischen den einzelnen Datenpunkten berücksichtigt. 
Bei einem neuen Benutzer beginnt die Portfoliohistorie mit einem Depotwert von 0 Euro. Das verfügbare Startkapital von 13.000 Euro ist nicht Bestandteil des Depotwerts.

Bei fehlenden historischen Daten wird ein entsprechender Hinweis angezeigt.
Chart.js wird zunächst über ein CDN eingebunden.
Eine lokale Bereitstellung der Bibliothek ist für die abschließende Inbetriebnahme vorgesehen.

#### 5.5.7 Automatische Aktualisierung

Die Datei dashboard.js übernimmt den Abruf und die Aktualisierung der Dashboard-Daten.

| Datenbereich | Aktualisierungsintervall |
|---|---|
| Dashboard-Kennzahlen | 20 Sekunden |
| Portfoliohistorie | 60 Sekunden |

Beide Datenquellen werden beim erstmaligen Öffnen des Dashboards unmittelbar abgefragt. Die automatische Aktualisierung verwendet setTimeout().Eine erneute Anfrage wird erst nach Abschluss der vorherigen Anfrage desselben Vorgangs geplant. Zusätzliche Statusvariablen verhindern gleichzeitige Anfragen desselben Vorgangs. Beim Verlassen des Dashboards werden die Aktualisierungstimer beendet.

#### 5.5.8 Ablauf der automatischen Aktualisierung

```mermaid
flowchart TD

    Start["Dashboard öffnen"]
    Request["Kennzahlen abrufen"]
    Response["Antwort abwarten"]
    Success{"Anfrage erfolgreich?"}
    Render["Kennzahlen aktualisieren"]
    Error["Fehlermeldung anzeigen"]
    Active{"Dashboard weiterhin aktiv?"}
    Wait["20 Sekunden warten"]
    End["Aktualisierung beenden"]

    Start --> Request --> Response --> Success

    Success -->|Ja| Render
    Success -->|Nein| Error

    Render --> Active
    Error --> Active

    Active -->|Ja| Wait --> Request
    Active -->|Nein| End

    classDef frontend fill:#dfeafa,stroke:#648bb9,color:#222
    classDef error fill:#fce3e3,stroke:#bf6565,color:#222

    class Start,Request,Response,Success,Render,Active,Wait,End frontend
    class Error error
```

Die Aktualisierung der Portfoliohistorie erfolgt nach demselben Prinzip mit einem Intervall von 60 Sekunden.

#### 5.5.9 Fehlerbehandlung

Bei nicht aktuellen Aktienkursen oder fehlenden Dividendeninformationen wird eine Warnung angezeigt.

Sind keine monatlichen Ausgaben hinterlegt, fordert ein Hinweis dazu auf, und der Button "Monatliche Ausgaben hinterlegen" führt zu den Einstellungen (Anforderungsanalyse 10.1 und 12.2, Ergänzung 27.11.2026). Sobald Ausgaben vorhanden sind, ist der Button ausgeblendet.

Bei Kommunikationsfehlern bleiben zuvor
erfolgreich geladene Werte erhalten. Der Benutzer wird darauf hingewiesen, dass diese Werte möglicherweise veraltet sind.

Ungültige oder abgelaufene Benutzersitzungen werden durch die gemeinsamen Authentifizierungsfunktionen behandelt.

#### 5.5.10 Überprüfung

Die automatisierten Tests 199 bis 206 überprüfen die Dashboard-Vorlage, die Kennzahlenelemente, die Diagrammelemente, die JavaScript-Einbindung und die Datenrouten.

Die manuellen Integrationstests 207 bis 215 überprüfen die tatsächliche Darstellung, die Zusammenarbeit mit dem Backend, die automatische Aktualisierung und die responsive Benutzeroberfläche.
Die Darstellung eines investierten Portfolios wird nach Implementierung der Kauf- und Verkaufsseiten zusätzlich überprüft.


### 5.6 Aktienübersicht

#### 5.6.1 Zielsetzung

Die Aktienübersicht ermöglicht die Darstellung, Suche, Sortierung und Auswahl verfügbarer Aktien.

Der Benutzer kann verschiedene Aktien anhand ihrer finanziellen Kennzahlen vergleichen.
Zusätzlich können historische Aktienkurse mehrerer Unternehmen gleichzeitig dargestellt werden.

#### 5.6.2 Aufbau der Benutzeroberfläche

Die HTML-Vorlage stocks.html erweitert die gemeinsame Basisvorlage base.html.

Die Aktienübersicht besteht aus:

- Suchfeld
- Sortierauswahl
- Aktientabelle
- Auswahlmöglichkeiten für den Aktienvergleich
- Kaufbuttons
- Gemeinsamer Zeitraumauswahl
- Prozentualem Kursdiagramm
- Absolutem Kursdiagramm

Die Aktientabelle enthält den Unternehmensnamen, das Aktienkürzel, den aktuellen Kurs, die absolute und prozentuale Kursveränderung, die jährliche Dividende je Aktie und die Dividendenrendite.

#### 5.6.3 Datenquellen

| Frontend-Datenroute | Verantwortlichkeit |
|---|---|
| GET /data/stocks | Verfügbare Aktieninformationen |
| GET /data/stocks/{stock_id}/history | Historische Aktienkurse |

Die historischen Kursdaten werden unter Angabe eines Start- und Endzeitpunkts abgefragt. Für jede ausgewählte Aktie erfolgt eine separate Anfrage. Die finanziellen Kennzahlen werden ausschließlich im Backend berechnet.

#### 5.6.4 Suche und Sortierung

Die Suche und Sortierung erfolgen innerhalb des Frontends. Die bereits geladenen Aktieninformationen werden in einem JavaScript-Array gespeichert. Die Suche berücksichtigt den Unternehmensnamen und das Aktienkürzel.

Die Sortierung unterstützt alphabetische und numerische Sortierkriterien. Fehlende numerische Werte werden unabhängig von der Sortierrichtung am Ende eingeordnet.

Die Suche und Sortierung erzeugen keine
zusätzlichen Backend-Anfragen.

#### 5.6.5 Aktienauswahl

Die ausgewählten Aktien-IDs werden in einem JavaScript-Set gespeichert. Dadurch wird eine mehrfache Auswahl derselben Aktie verhindert. Die Auswahl bleibt bei Änderungen der Suche, Sortierung und automatischen Aktualisierung erhalten.

Jeder ausgewählten Aktie wird eine
Diagrammfarbe zugeordnet. Die Farbe wird in beiden Diagrammen verwendet.

#### 5.6.6 Historische Kursentwicklung

Die historischen Kursinformationen werden mithilfe von Chart.js dargestellt. Das erste Diagramm enthält die prozentuale Kursentwicklung. Das zweite Diagramm enthält die absoluten historischen Aktienkurse in Euro.
Die prozentuale Kursentwicklung wird
vom Backend berechnet.

Für beide Diagramme stehen folgende
Zeiträume zur Verfügung:

- Eine Woche
- Ein Monat
- Sechs Monate
- Ein Jahr

Beide Diagramme verwenden denselben
ausgewählten Zeitraum.

#### 5.6.7 Automatische Aktualisierung

| Datenbereich | Aktualisierung |
|---|---|
| Aktieninformationen | Alle 20 Sekunden |
| Historische Kursinformationen | Alle 60 Sekunden |
| Historische Kursinformationen | Bei Änderung der Auswahl |
| Historische Kursinformationen | Bei Änderung des Zeitraums |

Die Aktualisierung erfolgt mithilfe
von setTimeout(). Statusvariablen verhindern parallel Aktualisierungsvorgänge derselben Datenquelle.
Eine Versionsnummer kennzeichnet Änderungen der Aktienauswahl und des Zeitraums. Antworten älterer Anfragen werden dadurch nicht mehr dargestellt, wenn die Auswahl inzwischen geändert wurde. Beim Verlassen der Aktienübersicht werden die Aktualisierungstimer beendet.

#### 5.6.8 Fehlerbehandlung

Nicht aktuelle Aktienkurse werden durch einen Hinweis gekennzeichnet. Fehlende finanzielle Kennzahlen werden durch einen Gedankenstrich dargestellt.

Bei fehlenden historischen Daten wird eine entsprechende Meldung angezeigt.
Sind gar keine Aktieninformationen vorhanden (etwa beim ersten Start ohne Daten), erscheint eine rote Fehlermeldung, die darauf hinweist, dass Käufe und Verkäufe nicht möglich sind (Anforderungsanalyse 12.2). Ohne Aktien gibt es auch keine Kaufen-Buttons.
Bei Kommunikationsfehlern der Aktienliste bleiben zuvor geladene Informationen erhalten.
Fehler beim Abruf einzelner Aktienhistorien verhindern nicht die Darstellung erfolgreich geladener Historien anderer Aktien.

#### 5.6.9 Navigation zum Aktienkauf

Jede Aktie besitzt einen Kaufbutton. Dieser verweist auf die Seite:

/stocks/{stock_id}/buy

Die tatsächliche Durchführung eines Aktienkaufs erfolgt nicht innerhalb der Aktienübersicht, sondern auf der separaten Kaufseite.

#### 5.6.10 Überprüfung

Die automatisierten Tests 216 bis 224 überprüfen die HTML-Vorlage, die Einbindung der JavaScript-Dateien, die Datenweiterleitung, die Fehlerbehandlung und die Kaufroute.

Die manuellen Integrationstests 225 bis 235 überprüfen die tatsächliche Benutzeroberfläche, die Suche, die Sortierung, die Aktienauswahl, die Diagramme und die automatische Aktualisierung. Tests mit vorhandenen Aktieninformationen setzen einen geeigneten Datenbestand voraus.


### 5.7 Aktienkauf und Aktienverkauf

#### 5.7.1 Zielsetzung

Die Kaufseite (`/stocks/{stock_id}/buy`) und die Verkaufsseite
(`/portfolio/{position_id}/sell`) führen Handelstransaktionen aus. Beide Seiten
teilen sich die JavaScript-Datei `trade.js`. Der Modus (`buy` oder `sell`) wird
über `data-trade-mode` am Wurzelelement der Vorlage festgelegt.

Der Verkauf bezieht sich immer auf **eine einzelne Kaufposition**. Damit wird die
Anforderung aus der Anforderungsanalyse (getrennte Kaufpositionen) vollständig
umgesetzt: Die Portfolioübersicht (5.8) bietet je Position einen Verkaufslink.

#### 5.7.2 Aufbau der Benutzeroberfläche

| Element | Kaufseite | Verkaufsseite |
|---|---|---|
| Stammdaten | Unternehmen, Kürzel, Kurs, Kursstand | zusätzlich Kaufdatum, Kaufpreis, gekaufte und verbleibende Anzahl |
| Grenzwert | Guthaben, maximal kaufbar | maximal verkaufbar |
| Eingabe | Anzahl, Button „Maximum übernehmen“ | Anzahl, Button „Alle verkaufen“ |
| Vorschau | Gesamtpreis | Verkaufserlös |
| Bestätigung | Dialog „Kauf bestätigen“ | Dialog „Verkauf bestätigen“ |
| Ergebnis | Kaufbestätigung | zusätzlich realisierter Gewinn in Euro und Prozent |

#### 5.7.3 Datenquellen

| Frontend-Datenroute | Backend-Endpunkt |
|---|---|
| GET /data/portfolio/buy/{stock_id} | GET /api/v1/portfolio/buy/{stock_id} |
| POST /data/portfolio/buy | POST /api/v1/portfolio/buy |
| GET /data/portfolio/sell/{position_id} | GET /api/v1/portfolio/sell/{position_id} |
| POST /data/portfolio/sell | POST /api/v1/portfolio/sell |

Der Request enthält `stock_id` bzw. `position_id`, `quantity` und
`confirmed_price`. Eine Benutzer-ID wird nie übertragen; das Backend ordnet die
Transaktion über den JWT dem Benutzer zu (Test T08).

#### 5.7.4 Geldbeträge ohne Gleitkomma

Die Seite rechnet intern in **Cent als `BigInt`** (`parseCents`,
`centsToDecimalString`). Der Preis wird aus dem Dezimalstring der API gelesen,
nie über `Number`. Dadurch gibt es keine Rundungsfehler, auch nicht am
Grenzwert `92233720368547758.07` (Test J09). Die verbindliche Berechnung bleibt im
Backend; die Vorschau im Browser ist nur eine Anzeige.

#### 5.7.5 Eingabeprüfung

Zulässig sind nur positive ganze Zahlen (`/^[1-9][0-9]{0,17}$/`). Abgelehnt werden
leere Eingabe, 0, negative Zahlen, Dezimalzahlen mit Komma oder Punkt, Text und
Werte über dem Maximum. Der Absendebutton bleibt dann gesperrt und ein Fehlertext
(`role="alert"`) erscheint.

#### 5.7.6 Sperre bei fehlendem oder nicht aktuellem Kurs

Ist der Kurs `null` oder `stock_data_current` nicht `true`, erscheint ein
Warnhinweis und Eingabe und Absendebutton bleiben gesperrt. Die serverseitige
Prüfung bleibt zusätzlich bestehen und wurde nicht verändert.

#### 5.7.7 Ablauf und Kursänderung (`PRICE_CHANGED`)

Siehe `Mermaid/04-sequenz-aktienkauf.md` und `../Doc/Mermaid/05-sequenz-aktienverkauf.md`.

1. „Kauf prüfen“ öffnet den Bestätigungsdialog mit Anzahl, Kurs und Gesamtbetrag.
2. „Verbindlich kaufen“ sendet **genau einen** Request. Während der Anfrage sind
   beide Dialogbuttons gesperrt, ein Zustandsflag verhindert Doppelklicks.
3. Antwortet das Backend mit `PRICE_CHANGED`, ist **nichts** gebucht. Die Seite
   übernimmt `current_price` und `max_quantity` aus `details`, berechnet den Betrag
   neu, prüft die Anzahl erneut und zeigt den Dialog mit Hinweis erneut an.
4. Erst ein weiterer ausdrücklicher Klick sendet eine neue Anfrage mit dem neuen
   Kurs. Eine automatische Wiederholung gibt es nie.

**Kursänderung bei offener Seite (Ergänzung 30.11.2026).** Bleibt die Kauf- oder
Verkaufsseite länger geöffnet, wird der angezeigte Kurs veraltet. Die Seite prüft
deshalb alle 20 Sekunden (`checkTradePrice`, `createPoller` aus `common.js`), ob sich
der Kurs geändert hat. Weicht er ab, erscheint ein Hinweis "Der Kurs hat sich von X
auf Y geändert" mit dem Button "Neuen Kurs übernehmen". Dabei gilt:

* Der angezeigte und bestätigte Kurs ändert sich **nie von selbst**. Die Anforderung
  "keine automatische Änderung des bestätigten Kurses während der Eingabe" bleibt
  erfüllt, der Benutzer erfährt eine Änderung aber früh statt erst beim Kaufen.
* Erst der Klick auf den Button lädt die Daten neu. Kurs, maximale Anzahl und
  Gesamtbetrag werden neu berechnet; die eingegebene Anzahl bleibt erhalten und wird
  neu geprüft.
* Bei offenem Bestätigungsdialog, laufender Transaktion oder nach einem unklaren
  Ergebnis findet keine Prüfung statt, damit sich Beträge nicht unter dem Benutzer
  ändern.
* Die Prüfung endet bei `pagehide` und startet nach der Wiederherstellung aus dem
  Browser-Cache neu. Ein Fehler der Anfrage verändert die Anzeige nicht.
* Die Absicherung durch das Backend (`PRICE_CHANGED` mit erneuter Bestätigung)
  bleibt unverändert bestehen.

#### 5.7.8 Fehlerbehandlung

| Fehler | Verhalten |
|---|---|
| `PRICE_CHANGED` | erneute Bestätigung (5.7.7) |
| `INSUFFICIENT_BALANCE`, `INSUFFICIENT_QUANTITY`, `TRADE_CONFLICT`, `STOCK_DATA_UNAVAILABLE` | Meldung, Dialog schließt, Daten werden neu geladen |
| `STOCK_NOT_FOUND`, `POSITION_NOT_FOUND` | Hinweisseite mit Link zurück |
| Timeout, Backend nicht erreichbar, ungültige Antwort, HTTP ≥ 500 | **Seite wird gesperrt** mit Hinweis, Portfolio und Transaktionen zu prüfen, da das Ergebnis unklar ist |
| HTTP 401 | Abmeldung und Weiterleitung zur Anmeldung |

Die Sperre bei unklarem Ergebnis verhindert, dass ein Benutzer nach einem
Timeout versehentlich doppelt kauft.

#### 5.7.9 Überprüfung

Backend-Verträge (T01–T25, 28 Prüfungen), Seitenrouten (F01–F05), Hilfsfunktionen
(J01–J10) und Browserverhalten (E01–E39) wurden in der Entwicklungsumgebung
ausgeführt; siehe `6-test_und_inbetriebnahme.md`.

**Bekannte Einschränkung:** Der Browsertest läuft in jsdom, nicht in einem echten
Browser. Layout, `<dialog>`-Darstellung und Tastaturfokus müssen manuell geprüft
werden (Tests M01–M08 in Kapitel 6.6).


### 5.8 Portfolioübersicht

#### 5.8.1 Zielsetzung und Aufbau

Route `/portfolio`, Datenroute `GET /data/portfolio`. Oben stehen drei Kennzahlen
(Portfoliowert, nicht realisierter Gewinn in Euro und Prozent), darunter die
Tabelle je Unternehmen. Ein Klick auf den Namen (ein `<button>` mit
`aria-expanded`) klappt die einzelnen Kaufpositionen mit Verkaufslink auf.

#### 5.8.2 Suche, Sortierung, Filter

Alles läuft im Browser ohne weitere Anfragen. Suche über Name und Kürzel.
Sortierung nach Name, Gesamtwert, Gewinn/Verlust und Dividendenrendite, jeweils
auf- und absteigend. Filter: alle, nur Gewinn, nur Verlust.
**Unbekannte Werte (`null`)** stehen bei jeder Sortierung am Ende und erscheinen
weder bei „Gewinn“ noch bei „Verlust“ (`compareNullable` in `common.js`).

#### 5.8.3 Aktualisierung

`createPoller` (`common.js`) ruft alle 20 Sekunden ab, **nach** Abschluss der
vorherigen Anfrage. Dadurch gibt es keine überlappenden Anfragen; der Abstand ist
Intervall plus Antwortzeit (siehe 5.12). Suche, Sortierung, Filter und die Menge
der aufgeklappten Unternehmen (`expandedStocks`) bleiben beim Neuzeichnen erhalten.
`pagehide` beendet den Dienst, `pageshow` mit `persisted` startet ihn neu; nach
`stop()` werden Antworten verworfen.

#### 5.8.4 Sonderfälle

Leeres Portfolio: Hinweis „Dein Portfolio ist leer“ und ein Button „Zur Aktienübersicht“ (Anforderungsanalyse 12.2). Keine Suchtreffer: eigener
Hinweis. Fehlgeschlagene Aktualisierung: letzte Daten bleiben mit Warnhinweis.
Nicht aktuelle Kurse: Hinweis „Nicht aktuell“ an der Zelle. Vollständig verkaufte
Positionen liefert das Backend nicht mehr; sie bleiben in der Historie sichtbar.


### 5.9 Dividendenübersicht

#### 5.9.1 Zielsetzung und Aufbau

Route `/portfolio/dividends`, Datenroute `GET /data/portfolio/dividends?period=…`.
Kennzahlen: jährlich brutto, jährlich netto, Ø monatlich netto, Ø vierteljährlich
netto sowie die Nettodividende des gewählten Zeitraums. Die Tabelle zeigt je
Unternehmen Anzahl, Dividende je Aktie und Jahr, Rhythmus, Nettobetrag, Anteil
(mit Balken) und Aktualisierungszeit.

Ein Diagramm ist in der Anforderungsanalyse (7.2) **nicht** gefordert und wurde
daher nicht umgesetzt. Der Anteil wird als Zahl und schlichter CSS-Balken gezeigt.

#### 5.9.2 Hinweise

Angezeigt werden: pauschaler Steuerabzug 30 %, Monats- und Quartalswerte sind
rechnerische Durchschnitte (kein Ausschüttungskalender), Dividenden werden nicht
gutgeschrieben.

#### 5.9.3 Unbekannte Dividenden

Ist `annual_dividend_per_share` `null`, zeigt die Tabelle einen Gedankenstrich,
**nicht 0 €**, und ein Hinweis weist auf unvollständige Summen hin. Der Rhythmus
wird mit einer Übersetzungstabelle angezeigt (`QUARTERLY` → „Vierteljährlich“), ein
unbekannter Text unverändert, `null` als Gedankenstrich.

#### 5.9.4 Aktualisierung

20 Sekunden, bei Zeitraumwechsel sofort (`trigger()`), ohne parallele Läufe.
Ein Zähler verwirft Antworten eines früheren Zeitraums.

#### 5.9.5 Herkunft der Dividendenwerte (wichtig)

TraderFox liefert **keinen Eurobetrag und keinen Rhythmus**, sondern je
Geschäftsjahr eine Dividendenrendite in Prozent. Siehe Kapitel 6.8
(Dividendennäherung). Die Werte der Seite sind daher eine **Schätzung auf
historischer Grundlage**, keine Ankündigung.


### 5.10 Transaktionshistorie

Route `/portfolio/transactions`, Datenroute `GET /data/portfolio/transactions`.
Die Daten werden **einmal beim Öffnen** und nach Wiederherstellung aus dem
Browser-Cache geladen, nicht zyklisch.

Funktionen: Suche (Name, Kürzel), Filter nach Art (alle, Käufe, Verkäufe), Filter
nach Zeitraum (Von/Bis), Sortierung nach Datum.

* Die Zeitraumfilter vergleichen den **Kalendertag in Europe/Berlin**
  (`getBerlinDay`), nicht den UTC-Tag. Ein Kauf um 23:30 UTC gehört damit zum
  Folgetag.
* Ist das Startdatum nach dem Enddatum, erscheint ein Fehlertext und die Tabelle
  bleibt leer (`validateDateRange`).
* Bei Käufen stehen Gedankenstriche statt realisierter Werte; bei Verkäufen sind
  Gewinn grün und Verlust rot.
* Es gibt keine Bearbeiten- oder Löschfunktion.


### 5.11 Einstellungen und Ausgabenverwaltung

Route `/settings`. Vier Bereiche:

1. **Persönliche Daten:** Benutzername und Geburtsdatum sind schreibgeschützt. Der
   Name wird mit `isValidFullName` aus `auth.js` geprüft und per
   `PUT /data/users/me/name` gespeichert.
2. **Passwort:** Aktuelles Passwort, neues Passwort und Bestätigung. Prüfung mit
   `isValidPassword` (`auth.js`), Übereinstimmung, dann `PUT /data/users/me/password`.
   Ein falsches aktuelles Passwort (HTTP 403) wird am Feld angezeigt. Nach Erfolg
   werden alle Felder geleert. Andere Sitzungen beendet das Backend. Die Felder
   haben `autocomplete`-Attribute und das Formular ein `action="javascript:void(0)"`,
   damit Passwörter nie per GET-Query übertragen werden.
3. **Monatliche Ausgaben:** Tabelle mit Summe. Hinzufügen und Bearbeiten über einen
   `<dialog>` mit vorausgefüllten Feldern, Löschen mit Bestätigungsdialog.
   `parseAmountInput` akzeptiert `1.234,56`, `1234.56` und `12,5` und lehnt 0,
   negative Werte, drei Nachkommastellen und Text ab. Doppelte Bezeichnungen
   (`EXPENSE_NAME_EXISTS`) erscheinen am Bezeichnungsfeld. Die Ausgaben werden
   nicht vom Guthaben abgezogen; das Dashboard liest die Summe beim Öffnen neu.
4. **Konto löschen:** Eigener Bereich mit Warnung, Dialog und Passwortabfrage. Bei
   falschem Passwort bleibt das Konto bestehen. Bei Erfolg wird die Sitzung entfernt
   und `/login` geöffnet. Das Passwortfeld wird beim Schließen und bei `pageshow`
   geleert.

Siehe `Mermaid/09-sequenz-einstellungen.md`.


### 5.12 Übergreifende Frontend-Prüfung

| Punkt | Stand |
|---|---|
| Navigation, aktive Punkte, Portfolio-Untermenü | Seiten rendern ohne Platzhalter (F01, F02); aktive Hervorhebung unverändert aus 5.3 |
| Platzhalterseite | `placeholder.html` bleibt als Rückfall in `render_page` bestehen, wird aber von keiner Route mehr genutzt |
| Chart.js | **lokal** unter `Frontend/static/vendor/chartjs/` (Version 4.4.9, MIT-Lizenz beigelegt), kein CDN mehr |
| Backend-Adresse | `127.0.0.1` einheitlich in `config.json`, Uvicorn und `main.py` |
| Aktualisierung | `createPoller`: nach Abschluss der Anfrage, keine Überlappung, Stop bei `pagehide`, Antworten nach `stop()` verworfen. Seiten mit Aktualisierung: Portfolio und Dividenden (20 s), Kauf- und Verkaufsseite (20 s Kursprüfung, siehe 5.7.7) |
| Dashboard | Lädt beim Öffnen sofort und danach alle 20 Sekunden; nur in einem anderen Browser-Tab kann der Stand bis zu 20 Sekunden alt sein (siehe Testdokument Kapitel 9, Punkt 14) |
| Leerzustände | Leeres Portfolio, fehlende Ausgaben, fehlende Aktieninformationen und die Abmeldung zeigen Hinweise bzw. Buttons gemäß Anforderungsanalyse 12.2, 10.1 und 3.4 (Ergänzung 30.11.2026) |
| Barrierefreiheit | Beschriftungen (`label for`), `role="alert"`, `aria-live`, `aria-invalid`, `aria-expanded`, `aria-label` an Aktionsbuttons |
| Tabellen | `.table-container` mit horizontalem Scrollen |

**Zur Aktualisierung (10.3 der Projektübergabe):** Der Abstand zweier
Anfragestarts beträgt Intervall plus Antwortdauer. Das entspricht „alle 20
Sekunden“ nur näherungsweise. Es wurde bewusst beibehalten, weil es überlappende
Anfragen sicher ausschließt. Laufende Anfragen werden beim Seitenwechsel **nicht**
abgebrochen (kein `AbortController`), ihre Antworten aber verworfen.

**Nicht geprüft (nur manuell möglich):** Responsive Darstellung, Tastaturbedienung
und Fokuszustände im echten Browser, Browser-Konsole, Network-Reiter,
Zurück-Funktion nach Logout. Siehe Tests M01–M12.
