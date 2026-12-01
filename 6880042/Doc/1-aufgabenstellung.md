
# Aufgabenstellung – DividendLife

## 1. Projektbeschreibung

DividendLife ist eine Börsen- und Dividenden-Simulation. Benutzer können mit virtuellem Geld Aktien von Unternehmen aus dem DAX kaufen und verkaufen. Dabei werden möglichst aktuelle Aktienkurse verwendet, sodass die Simulation einen realitätsnahen Einblick in den Aktienhandel ermöglicht.

Neben dem Aktienhandel liegt der Schwerpunkt auf Dividenden. Die Benutzer sollen lernen, wie sie durch den Besitz von Aktien regelmäßige Dividendeneinnahmen erzielen und damit ihre persönlichen monatlichen Ausgaben decken können.

Jeder Benutzer erhält dabei ein eigenes Konto und somit auch einen individuellen Spielstand.

## 2. Zielsetzung

Das Ziel von DividendLife ist es, spielerisch den Aktienhandel und insbesondere das Investieren in Dividendenaktien kennenzulernen.

Jeder Benutzer startet mit einem virtuellen Startkapital von 13.000 €. Dieses Kapital kann zum Kauf von Aktien eingesetzt werden. Durch Kursveränderungen entstehen Gewinne oder Verluste. Zusätzlich erhalten die Benutzer auf Grundlage ihrer gehaltenen Aktien berechnete Dividendeneinnahmen.

Das übergeordnete Spielziel besteht darin, die eigenen monatlichen Ausgaben möglichst vollständig durch die Nettodividenden zu decken.

Der sogenannte Deckungsgrad zeigt an, wie viel Prozent der monatlichen Ausgaben durch Dividendeneinnahmen finanziert werden können.

## 3. Zielgruppe

DividendLife richtet sich an Menschen aller Altersgruppen, die sich spielerisch mit Aktien, Börsenkursen und Dividenden beschäftigen möchten. Somit kann DividendenLife auch als einstieg in den Aktienhandel dienen. 

## 4. Fachliche Regeln und Rahmenbedingungen

Für die Simulation gelten folgende festgelegte Regeln:

| Bereich | Festlegung |
|---|---|
| Startkapital | 13.000 € pro Benutzer |
| Aktienauswahl | DAX |
| Kaufmenge | Nur ganze Aktien |
| Kaufpreis | Aktuell angezeigter Kurs |
| Verkaufspreis | Aktuell angezeigter Kurs |
| Verkaufsgebühren | Keine |
| Steuerabzug | Pauschal 30 % |
| Kursaktualisierung | Alle 20 Sekunden |
| Fehlende Kursdaten | Letzten bekannten Kurs anzeigen |
| Historische Kursdaten | Werden nicht gespeichert (Erweiterung, siehe Hinweis unten) |
| Ausgaben | Individuell konfigurierbar |
| Dividendenansicht | Monatlich, quartalsweise und jährlich |
| Spielstände | Individuell pro Benutzer |

## 5. Funktionsumfang

### 5.1 Benutzerverwaltung

- Benutzer können sich registrieren.
- oder Benutzer können sich mit ihren Zugangsdaten anmelden.
- Für jeden Benutzer wird ein eigener Spielstand angelegt und gespeichert.
- Jeder Benutzer hat ein eigenes Startkapital, Portfolio und eigene Ausgaben.
- Persönliche Daten werden mit fiktiven Angaben erfasst.


### 5.2 Dashboard

Das Dashboard dient als zentrale Übersichtsseite nach der Anmeldung.

Es soll unter anderem folgende Informationen anzeigen:

- Verfügbares virtuelles Guthaben
- Aktueller Gesamtwert des Aktienportfolios
- Bereits investiertes Kapital
- Realisierte Gewinne und Verluste aus Aktienverkäufen
- Unrealisierte Gewinne und Verluste
- Berechnete Dividendeneinnahmen
- Monatliche Ausgaben
- Deckungsgrad der Ausgaben durch Dividenden

### 5.3 Aktienübersicht

Die Aktienübersicht ermöglicht es den Benutzern, sich über die verfügbaren Aktien und deren Dividenden zu informieren. Sie bildet die Grundlage für den Aktienhandel innerhalb der Simulation. Hierfür werden die Aktienkurse und weitere relevante Informationen zu den im DAX gelisteten Unternehmen aus einer externen Datenquelle abgerufen und in der Anwendung dargestellt.

Zu den angezeigten Informationen gehören:

- Übersicht der verfügbaren Aktien
- Anzeige der aktuellen Aktienkurse
- Anzeige der Dividendeninformationen zu den jeweiligen Aktien
- Möglichkeit, Aktien für das eigene Portfolio auszuwählen

Die Aktienkurse sollen möglichst alle 20 Sekunden aktualisiert werden. Falls keine neuen Kursdaten verfügbar sind, wird der zuletzt bekannte Kurs angezeigt.

Historische Aktienkursverläufe werden nicht gespeichert werden.

> **Ergänzung vom 27.11.2026 (Abweichung in der Umsetzung):** Die ursprüngliche
> Festlegung, historische Kursverläufe nicht zu speichern, wurde in der
> Anforderungsanalyse (Abschnitt 5.4 und 11.3) bewusst erweitert. Zur Darstellung der
> Kursdiagramme in der Aktienübersicht speichert DividendLife an Handelstagen um
> 09:00 und 17:30 Uhr einen Kurs je Aktie in der Tabelle `stock_price_history`.
> Die ursprüngliche Regel bleibt für die Aufgabenstellung dokumentiert, die
> Umsetzung folgt der Anforderungsanalyse.

### 5.4 Aktien kaufen und verkaufen

Die Anwendung ermöglicht es den Benutzern, Aktien zu kaufen und bereits erworbene Aktien wieder zu verkaufen. Dadurch können sie ihr eigenes Aktienportfolio aufbauen und verwalten.

Der Kauf und Verkauf von Aktien gehört zu den zentralen Funktionen der Simulation. Die durchgeführten Transaktionen müssen dem jeweiligen Benutzer zugeordnet und in seinem individuellen Spielstand gespeichert werden.

**Dabei gelten folgende Regeln:**

| Aktien kaufen | Aktien verkaufen |
|---|---|
| Der Kauf erfolgt mit dem virtuellen Guthaben des Benutzers. | Der Verkaufserlös wird dem virtuellen Guthaben des Benutzers gutgeschrieben. |
| Es können ausschließlich ganze Aktien gekauft werden. | Es können nur Aktien verkauft werden, die sich im eigenen Portfolio befinden. |
| Der Kauf erfolgt zum aktuell angezeigten Aktienkurs. | Der Verkauf erfolgt zum aktuell angezeigten Aktienkurs. |
| Das verfügbare Guthaben darf nicht überschritten werden. | Es werden keine Verkaufsgebühren berechnet. |
| Der Kauf wird im individuellen Spielstand gespeichert. | Der tatsächlich erzielte Gewinn oder Verlust wird angezeigt. |

### 5.5 Portfolioverwaltung

Jeder Benutzer kann sein eigenes Aktienportfolio zusammenstellen und verwalten. Das Portfolio bietet eine Übersicht über die aktuell gehaltenen Aktien und deren Wertentwicklung.

Informationen welche dargestellt werden lauten:

- Gehaltene Aktien
- Anzahl der gehaltenen Aktien
- Aktueller Wert der einzelnen Aktienpositionen
- Gesamtwert des Portfolios
- Unrealisierte Gewinne und Verluste der gehaltenen Aktien

### 5.6 Ausgabenkonfiguration

DividendLife soll zeigen, ob die Einnahmen aus Aktien-Dividenden ausreichen, um die persönlichen monatlichen Ausgaben zu bezahlen. Damit der Deckungsgrad der Ausgaben durch Dividendeneinnahmen berechnet werden kann, müssen Benutzer ihre monatlichen Ausgaben individuell in der Anwendung erfassen können.

Dazu können verschiedene Ausgabenposten mit den jeweiligen Beträgen angelegt werden. Benutzer haben jederzeit die Möglichkeit, bestehende Ausgabenposten zu bearbeiten, neue Posten hinzuzufügen oder nicht mehr benötigte Posten zu löschen. Die Anwendung berechnet aus den eingetragenen Beträgen automatisch die gesamten monatlichen Ausgaben. 

Die erfassten monatlichen Ausgaben werden anschließend mit den berechneten Dividendeneinnahmen verglichen und bilden die Grundlage für die Berechnung des Deckungsgrades.

### 5.7 Dividendenberechnung

Die Dividendeneinnahmen werden auf Grundlage der gehaltenen Aktien berechnet.

Benutzer können dabei im Spiel zwischen verschiedenen Betrachtungszeiträumen wechseln:

□ Monatlich　　□ Quartalsweise　　□ Jährlich

Die Dividendenberechnung berücksichtigt einen pauschalen Steuerabzug von 30 %. Daraus ergibt sich, dass die Nettodividende aus der Bruttodividende abzüglich des Steueranteils entsteht.

### 5.8 Deckungsgrad

Der Deckungsgrad zeigt an, wie viel Prozent der monatlichen Ausgaben durch die Nettodividenden gedeckt werden.

Die Berechnung dafür lautet:

**Deckungsgrad = (monatliche Nettodividenden / monatliche Ausgaben) × 100**

Das langfristige Ziel ist ein Deckungsgrad von mindestens 100 %.|

## 6. Zu speichernde Daten

Die Anwendung muss die für die Simulation benötigten Informationen dauerhaft speichern. Dazu gehören insbesondere die Benutzerdaten, das virtuelle Guthaben, die gekauften und verkauften Aktien sowie die individuellen monatlichen Ausgaben. Auch die für die Berechnung der Dividendeneinnahmen benötigten Informationen müssen gespeichert werden.

Die Speicherung erfolgt in einer Datenbank. Dadurch bleiben die individuellen Spielstände und Einstellungen der Benutzer auch nach dem Schließen der Anwendung erhalten. Die Daten müssen den jeweiligen Benutzern eindeutig zugeordnet werden, sodass jeder Benutzer ausschließlich auf seinen eigenen Spielstand zugreifen kann.

Die Datenbank soll mindestens zwei bis drei Tabellen enthalten. Die genaue Tabellenstruktur und die Beziehungen zwischen den Tabellen werden in der späteren Planungsphase festgelegt.

## 7. Technische und organisatorische Rahmenbedingungen

Für die Umsetzung gelten folgende Anforderungen:

- Das Backend wird mit Python umgesetzt.
- Frontend und Backend müssen voneinander getrennt sein.
- Beide Bereiche sollen über eigene Skripte separat gestartet werden können.
- Die Kommunikation zwischen Frontend und Backend erfolgt über eine Schnittstelle.
- Ein direkter Zugriff des Frontends auf interne Backend-Funktionen ist nicht zulässig.
- FastAPI soll für die Schnittstelle betrachtet werden.
- SQLAlchemy soll für die Datenbankanbindung verwendet werden.
- SQLite soll als Datenbank eingesetzt werden.
- DBeaver soll zur Verwaltung und Betrachtung der Datenbank verwendet werden.
- Die Datenbank muss die individuellen Spielstände der Benutzer speichern.

### 8. Dokumentation und Nachweise

Folgende Dokumentationsbestandteile sind vorgesehen:

- README.md mit Projektbeschreibung und Informationen zur Installation und Nutzung
- requirements.txt mit den benötigten Python-Paketen
- config.json für Konfigurationseinstellungen
- Mermaid-Diagramme zur Darstellung der Aufgabenstellung und des Programmaufbaus
- Klassendiagramm
- Ablaufdiagramm
- Sequenzdiagramme
- Datenbankschema
- Testbeschreibungen mit Test-ID, Testfall, Vorbereitung, Eingabe und erwartetem Ergebnis
- Umfassende Docstrings für Module, Klassen und Funktionen
- Kritische Reflexion des Einsatzes von KI

Die Mermaid-Diagramme werden im Ordner `Doc/Mermaid` abgelegt.

Für jede Funktion sollen mindestens zwei Testfälle beschrieben werden. Die Tests werden entsprechend der Projektaufgabe beschrieben und nicht implementiert.

