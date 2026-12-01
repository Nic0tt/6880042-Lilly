
# Systemanalyse

## 1. Aufteilung der Anwendung

Die Anwendung DividendLife wird zunächst in fünf zentrale Hauptbereiche unterteilt. Jeder Bereich übernimmt bestimmte Aufgaben innerhalb der Anwendung.

| Hauptbereich | Aufgaben |
|---|---|
| Benutzerverwaltung | Registrierung, Login und Verwaltung der persönlichen Benutzerdaten sowie Zuordnung der individuellen Spielstände |
| Dashboard | Zentrale Übersicht z.B über den Spielstand, das virtuelle Guthaben, das Portfolio, die Dividendeneinnahmen und den Deckungsgrad |
| Aktienübersicht | Anzeige der verfügbaren DAX-Aktien, ihrer aktuellen Kurse und Dividendeninformationen sowie Auswahl und Einleitung von Aktienkäufen |
| Portfolio | Verwaltung der gekauften Aktien, Berechnung der Gewinne und Verluste sowie Auswahl und Durchführung von Aktienverkäufen |
| Einstellungen | Individuelle Konfiguration der monatlichen Ausgaben und Auswahl der Darstellungsform der Dividendeneinnahmen |

Die fünf Hauptbereiche bilden die Grundlage für die weitere Planung der Anwendung. Neben diesen sichtbaren Bereichen gibt es auch Aufgaben, die im Hintergrund ausgeführt werden. Dazu gehören beispielsweise die Berechnung der Dividendeneinnahmen und die Aktualisierung der Aktienkurse.

## 2. Kommunikation zwischen den Hauptbereichen

Die einzelnen Hauptbereiche müssen miteinander kommunizieren, um Informationen auszutauschen und die verschiedenen Funktionen der Anwendung zu ermöglichen.

### 2.1 Beziehungen zwischen den Bereichen

**Benutzerverwaltung**

Die Benutzerverwaltung stellt sicher, dass jeder Benutzer ein eigenes Konto und einen individuellen Spielstand besitzt. Nach einer erfolgreichen Anmeldung wird der Benutzer zu seinem Dashboard weitergeleitet. Die anderen Bereiche benötigen ebenfalls Informationen darüber, welcher Benutzer gerade angemeldet ist, damit die jeweiligen Daten korrekt zugeordnet und angezeigt werden können.

**Dashboard**

Das Dashboard dient als zentrale Übersichtsseite der Anwendung. Es erhält Informationen aus den anderen Bereichen und stellt diese zusammengefasst dar.
Das Dashboard übernimmt dabei hauptsächlich die Darstellung der Informationen. Berechnungen und Datenverwaltung sollen möglichst in den dafür zuständigen Bereichen stattfinden.

**Aktienübersicht und Portfolio**

Die Aktienübersicht ermöglicht es dem Benutzer, verfügbare Aktien auszuwählen und Käufe einzuleiten. Wird eine Aktie gekauft, müssen die entsprechenden Informationen an das Portfolio übergeben werden. Dort wird der Bestand des Benutzers aktualisiert.

Auch beim Verkauf einer Aktie müssen die Bereiche zusammenarbeiten. Das Portfolio stellt sicher, dass nur tatsächlich gehaltene Aktien verkauft werden können. Nach einem Verkauf werden der Bestand und das virtuelle Guthaben entsprechend angepasst.

**Aktienübersicht und externe Datenquelle**

Die Aktienübersicht benötigt aktuelle Aktienkurse, um diese dem Benutzer anzeigen zu können. Dafür soll eine externe Datenquelle angebunden werden. Die Anwendung ruft die benötigten Kursinformationen ab und stellt sie in der Aktienübersicht dar.

**Einstellungen und Dividendenberechnung**

In den Einstellungen kann der Benutzer unter anderem seine monatlichen Ausgaben erfassen und die gewünschte Darstellungsform der Dividendeneinnahmen auswählen. Diese Informationen werden für die Berechnung der Dividendeneinnahmen und des Deckungsgrades benötigt.


### 2.2 Schaubild der Kommunikation

Das folgende Schaubild veranschaulicht die geplanten Kommunikationswege zwischen den Hauptbereichen sowie die Aufgaben, die im Hintergrund ausgeführt werden. Dabei wird zwischen der Benutzeroberfläche (Frontend), den fachlichen Aufgaben im Hintergrund (Backend) und externen Datenquellen unterschieden.

```mermaid
flowchart TD

    %% BENUTZEROBERFLÄCHE
    subgraph FRONTEND["Benutzeroberfläche (Frontend)"]
        direction TB
        U["Benutzerverwaltung"]
        D["Dashboard"]
        A["Aktienübersicht"]
        P["Portfolio"]
        E["Einstellungen"]
    end

    %% HINTERGRUNDAUFGABEN
    subgraph BACKEND["Fachliche Aufgaben im Hintergrund (Backend)"]
        direction TB
        BS["Benutzerdienst<br/>Login prüfen,<br/>Benutzerdaten und Spielstände verwalten"]
        AS["Aktienservice<br/>Kursdaten verarbeiten,<br/>Käufe und Verkäufe abwickeln"]
        DV["Dividendenberechnung"]
        ES["Ausgabenverwaltung<br/>monatliche Gesamtausgaben berechnen"]
        GS["Deckungsgradberechnung"]
    end

    %% EXTERNE DATENQUELLE
    K["Externe Kursdatenquelle"]

    %% BENUTZERVERWALTUNG
    U -->|"Registrierung, Login,<br/>Änderung von Benutzerdaten"| BS
    BS -->|"Anmeldestatus und<br/>Benutzerinformationen"| D
    BS -.->|"Benutzerzuordnung"| A
    BS -.->|"Benutzerzuordnung"| P
    BS -.->|"Benutzerzuordnung"| E

    %% AKTIEN UND KURSE
    A -->|"Aktueller Aktienkurs"| K
    K -->|"Abgerufene Kursdaten"| A

    %% KAUF UND VERKAUF
    A -->|"Kaufauftrag mit Aktie<br/>und Anzahl"| P
    P -->|"Aktualisierter Bestand"| A

    %% DIVIDENDENBERECHNUNG
    P -->|"Gehaltene Aktien"| DV
    A -->|"Aktien- und<br/>Dividendeninformationen"| DV
    E -.->|"Gewünschte<br/>Darstellungsform"| DV

    %% DASHBOARD
    P ==> D
    E -->|"Monatliche Ausgaben"| D
    DV ==> D

    %% EINSTELLUNGEN
    E -->|"Ausgabenposten<br/>und Beträge"| ES
    DV -->|"Dividendenergebnisse"| E

    %% DECKUNGSGRAD
    DV -->|"Dividendeneinnahmen"| GS
    ES -->|"Monatliche Gesamtausgaben"| GS
    GS ==> D

    %% FARBEN DER EINZELNEN TEXTFELDER
    classDef frontend fill:#dceeff,stroke:#3985c9,stroke-width:2px,color:#17324d
    classDef backend fill:#e2f2dc,stroke:#559b50,stroke-width:2px,color:#214b20
    classDef external fill:#eee0f8,stroke:#9665b5,stroke-width:2px,color:#482d5d

    class U,D,A,P,E frontend
    class BS,AS,DV,ES,GS backend
    class K external

    %% HINTERGRUND DER GRUPPEN TRANSPARENT
    style FRONTEND fill:transparent,stroke:transparent,color:inherit
    style BACKEND fill:transparent,stroke:transparent,color:inherit
```

**Legende:**

| Darstellung | Bedeutung |
|---|---|
| Blaues Textfeld | Benutzeroberfläche (Frontend) |
| Grünes Textfeld | Fachliche Aufgaben im Hintergrund (Backend) |
| Violettes Textfeld | Externe Datenquelle |
| Durchgezogener Pfeil (→) | Allgemeine Datenübertragung oder Auftragsweitergabe |
| Gestrichelter Pfeil (-.->) | Benutzerzuordnung oder Konfiguration |
| Doppelter Pfeil (==>) | Übergabe berechneter Ergebnisse |


Die dargestellten Kommunikationswege und ausgetauschten Informationen dienen zunächst als Beispiele und stellen eine erste Übersicht dar. Im weiteren Planungsverlauf können zusätzliche Informationen, Datenverbindungen und Kommunikationswege ergänzt oder angepasst werden. Die genaue technische Umsetzung und die dafür notwendigen Schnittstellen werden in den späteren Planungsphasen festgelegt.

## 3. Kohäsion und Kopplung

Bei der Aufteilung der Anwendung wird darauf geachtet, dass jeder Hauptbereich möglichst eigenständig seine zugehörigen Aufgaben übernimmt. Dadurch sollen unnötige Abhängigkeiten und doppelte Berechnungen vermieden werden.

### 3.1 Kohäsion

Kohäsion beschreibt, wie gut die Aufgaben innerhalb eines Bereichs thematisch zusammenpassen. Eine hohe Kohäsion bedeutet, dass ein Bereich möglichst klar abgegrenzte und zusammengehörige Aufgaben übernimmt.

Bei DividendLife bedeutet das beispielsweise, dass das Portfolio für die Verwaltung der gehaltenen Aktien und die Berechnung der damit verbundenen Gewinne und Verluste zuständig ist. Diese Aufgaben gehören thematisch zusammen und sollten deshalb nicht auf verschiedene Bereiche verteilt werden.

Auch die Benutzerverwaltung sollte sich auf die Verwaltung der Benutzerkonten und die Anmeldung konzentrieren, anstatt beispielsweise Aktienkäufe oder Dividendeneinnahmen selbst zu verwalten.

### 3.2 Kopplung

Kopplung beschreibt, wie stark verschiedene Bereiche voneinander abhängig sind. Eine geringe Kopplung bedeutet, dass die Bereiche möglichst unabhängig voneinander arbeiten und nur die Informationen austauschen, die tatsächlich benötigt werden.

Bei DividendLife soll beispielsweise das Dashboard die bereits berechneten Gewinne und Verluste vom Portfolio erhalten. Das Dashboard muss diese Berechnungen nicht selbst erneut durchführen. Es verwendet lediglich die Ergebnisse, um sie dem Benutzer anzuzeigen.

Ebenso soll die Aktienübersicht nicht selbst die Bestände des Portfolios verwalten. Sie leitet einen Kaufauftrag an den dafür zuständigen Bereich weiter.

### 3.3 Umsetzung der Prinzipien in DividendLife

Für die weitere Entwicklung werden daher folgende Grundsätze berücksichtigt:

- Jeder Hauptbereich übernimmt möglichst eigenständig seine thematisch zugehörigen Aufgaben.
- Berechnungen werden möglichst an einer zentralen Stelle durchgeführt und nicht mehrfach in verschiedenen Bereichen wiederholt.Das bedeutet, dass andere Bereiche bereits vorhandenen Ergebnisse verwenden, anstatt dieselben Berechnungen erneut durchzuführen.
- Zwischen den Bereichen werden nur die Informationen ausgetauscht, die für die jeweilige Aufgabe benötigt werden.
- Die Aufgaben der einzelnen Bereiche sollen klar voneinander abgegrenzt sein.

Durch diese Aufteilung soll die Anwendung übersichtlich, verständlich und später leichter erweiterbar bleiben.

## 4. Wahl des Programmierparadigmas

Für DividendLife wird die objektorientierte Programmierung als grundlegendes Programmierparadigma gewählt.

Die Anwendung enthält verschiedene eigenständige Elemente wie Benutzer, Aktien, Portfolios und Ausgaben. Diese besitzen jeweils eigene Daten und zugehörige Aufgaben. Durch die objektorientierte Programmierung können zusammengehörige Daten und Funktionen sinnvoll zusammengefasst und voneinander abgegrenzt werden.

Ein weiterer Vorteil ist, dass sich die Anwendung dadurch in überschaubare Bestandteile aufteilen lässt. Die einzelnen Bestandteile können miteinander interagieren, ohne dass jeder Bereich sämtliche Aufgaben selbst übernehmen muss.

Die objektorientierte Programmierung unterstützt somit die angestrebte Struktur mit klar abgegrenzten Verantwortlichkeiten und möglichst geringer Kopplung zwischen den einzelnen Bereichen.

