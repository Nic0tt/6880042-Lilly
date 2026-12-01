# 03 – Anforderungsanalyse

Bei der Anforderungsanalyse gehen wir nun tiefer in die Materie. Bisher wurden sich oberflächliche gedanken gemacht über die verschiedenen Klassen und deren zusammenhängen. Nun geht es darum ganz genau aufzuzeigen , wie sich die Anwendungen in verschiedenen Situationen verhalten soll. Dadurch steht schon fest was beim eigentlichen Programmieren berücksichtigt werden soll. 
Um auf alle benötigten Informationen einzugehen, hangelt man sich an den W-Fragen entlang. 

| Frage | Was soll geklärt werden |
|---|---|
|Wer? | Wer verwendet die Funktion? |
| Was? | Was soll die Funktion ermöglichen? |
| Wann? | Was wird sie ausgeführt? |
| Wie? | Wie läuft der Vorgang genau ab? |
| Was passiert, wenn? | Welche Sonderfälle und Fehler können auftreten ? |

Zusätzlich zu all dem wird überprüft, ob rechtliche oder technische Rahmenbedingungen berücksichtigt werden müssen.

## 1. Ziel der Anforderungsanalyse

## 2. Allgemeine Benutzeroberfläche und Navigation

Das Dashboard ist über eine horizontale Menüleiste am oberen Bildschirmrand mit den weiteren Hauptbereichen von DividendLife verbunden.

Über diese Menüleiste kann der Benutzer zwischen den verschiedenen Seiten der Anwendung wechseln. Die endgültige Reihenfolge der einzelnen Seiten wird zu einem späteren Zeitpunkt festgelegt.

## 3. Benutzerverwaltung

### 3.1 Registrierung

Für die Nutzung von DividendLife muss jeder Benutzer zunächst ein eigenes Benutzerkonto erstellen. Bei der Registrierung werden der vollständige Name, das Geburtsdatum, ein Benutzername und ein Passwort abgefragt. Das Passwort muss zur Bestätigung ein zweites Mal eingegeben werden. Beide Passworteingaben müssen übereinstimmen.

Jeder Benutzername darf nur einmal vergeben werden. Ist ein Benutzername bereits vorhanden, wird eine entsprechende Fehlermeldung angezeigt. Nach erfolgreicher Registrierung wird der Benutzer automatisch angemeldet und direkt zum Dashboard weitergeleitet. Ein erneuter Login ist nicht erforderlich. Im Hintergrund wird währenddessen ein neues Benutzerkonto mit einem virtuellen Startkapital von 13.000 € angelegt. Dieses Startkapital wird dem jeweiligen Benutzerkonto zugeordnet.

### 3.2 Login

Für die Anmeldung werden der Benutzername und das dazugehörige Passwort abgefragt. Das System überprüft, ob die eingegebenen Zugangsdaten korrekt sind. Stimmen Benutzername und Passwort nicht überein oder existiert der Benutzername nicht, wird eine Fehlermeldung angezeigt.

Bei erfolgreicher Anmeldung wird der Benutzer zum Dashboard weitergeleitet. Dort wird sein individueller Spielstand geladen. Die Anmeldung gilt ausschließlich für die aktuelle Nutzungssitzung.
Eine dauerhafte Anmeldung oder eine Funktion zum Angemeldetbleiben
ist nicht vorgesehen. Im Hintergrund bekommt die Sitzung dabei einen JWT der 60 Minuten gültig ist. Läuft diese Zeit aus, muss der Benutzer sivch erneut anmelden.

Nach einer Abmeldung oder dem Schließen der Anwendung muss der
Benutzer bei einer erneuten Nutzung seinen Benutzernamen und sein
Passwort erneut eingeben. Der gespeicherte Spielstand bleibt
dabei unverändert erhalten.

### 3.3 Speicherung und Wiederherstellung des Spielstands

Der individuelle Spielstand jedes Benutzers wird dauerhaft in einer Datenbank gespeichert. Dazu gehören unter anderem das virtuelle Guthaben, die gehaltenen Aktien, die getätigten Käufe und Verkäufe sowie die persönlichen Einstellungen.

Der Spielstand wird während der Nutzung von DividendLife automatisch gespeichert. Dies erfolgt insbesondere nach einem Aktienkauf oder -verkauf sowie nach Änderungen an den persönlichen Einstellungen und Ausgaben. Dadurch bleibt der Spielstand auch dann erhalten, wenn die Anwendung ohne vorherige Abmeldung geschlossen wird.

Meldet sich der Benutzer zu einem späteren Zeitpunkt erneut an, wird sein zuletzt gespeicherter Spielstand geladen. Jeder Benutzer kann ausschließlich auf seinen eigenen Spielstand zugreifen. Nach einer erfolgreichen Anmeldung werden die zuletzt zentral aktualisierten Aktieninformationen verwendet. Auf Grundlage dieser Daten werden der aktuelle Depotwert, die unrealisierten Gewinne und Verluste sowie weitere kursabhängige Kennzahlen neu berechnet.


### 3.4 Abmeldung

In der Benutzeroberfläche befindet sich ein Abmeldebutton, über den der Benutzer die Abmeldung aufrufen kann. Nach dem Anklicken erhält er die Möglichkeit, sich abzumelden.

Bestätigt der Benutzer die Abmeldung, werden eventuell noch nicht gespeicherte Änderungen im Hintergrund in der Datenbank gespeichert. Währenddessen wird dem Benutzer angezeigt, dass der Abmeldevorgang läuft. Sobald die Speicherung abgeschlossen ist, wird er automatisch zur Login-Seite weitergeleitet.
Von dort aus kann sich der Benutzer erneut anmelden oder DividendLife schließen.

### 3.5 Kontolöschung

Der Benutzer hat die Möglichkeit, sein Benutzerkonto vollständig zu löschen. Dazu wird eine entsprechende Funktion in der Benutzeroberfläche bereitgestellt.

Vor der endgültigen Löschung muss der Benutzer sein aktuelles Passwort erneut eingeben. Nur wenn das eingegebene Passwort mit dem hinterlegten Passwort übereinstimmt, wird die Kontolöschung durchgeführt. Bei einer falschen Eingabe wird eine Fehlermeldung angezeigt und das Benutzerkonto bleibt bestehen.

Nach der Bestätigung werden das Benutzerkonto sowie alle damit verbundenen Daten, einschließlich des Spielstands, des Aktienportfolios, der Kauf- und Verkaufsinformationen, der Ausgaben und der persönlichen Einstellungen, dauerhaft aus der Datenbank entfernt. Anschließend wird der Benutzer zur Login-Seite weitergeleitet.

## 4. Dashboard

Das Dashboard ist die zentrale Startseite von DividendLife. Nach einer erfolgreichen Anmeldung wird der Benutzer automatisch dorthin weitergeleitet. Es bietet eine kompakte Übersicht über den aktuellen finanziellen Stand und die Entwicklung des eigenen Portfolios.

### 4.1 Finanzielle Übersicht

Auf dem Dashboard werden folgende Informationen angezeigt:

- **Virtuelles Guthaben:** Zeigt an, wie viel virtuelles Geld dem Benutzer noch zum Investieren zur Verfügung steht.
- **Depotwert:** Zeigt den aktuellen Gesamtwert aller gehaltenen Aktien an. Der Wert wird anhand der aktuellen Aktienkurse berechnet.
- **Gewinn / Verlust:** Wird direkt unter dem Depotwert angezeigt und gibt an, wie viel Gewinn oder Verlust mit dem aktuellen Aktienbestand erzielt wurde.

Ein zusätzlicher Gesamtvermögenswert wird nicht benötigt, da sich dieser aus dem virtuellen Guthaben und dem aktuellen Depotwert zusammensetzen lässt.

> **Ergänzung vom 27.11.2026 (Angleichung an die Aufgabenstellung 5.2):** Die Aufgabenstellung nennt für das Dashboard zusätzlich folgende Informationen, die hier ursprünglich nicht vorgesehen waren. Sie werden seitdem ebenfalls angezeigt:
>
> - **Investiertes Kapital:** Einkaufswert der noch gehaltenen Aktien (verbleibende Anzahl × ursprünglicher Kaufpreis). Verkaufte Aktien zählen nicht mehr dazu.
> - **Realisierter Gewinn oder Verlust:** Summe der Ergebnisse aller bisherigen Verkäufe in Euro. Die einzelnen Verkäufe stehen weiterhin in der Transaktionshistorie (Abschnitt 7.3).
> - **Erwartete Dividende pro Monat:** Erwartete Netto-Dividende als monatlicher Durchschnitt, also die Größe, aus der der Deckungsgrad entsteht. Ist sie nicht berechenbar, wird ein Gedankenstrich statt 0 € angezeigt.
>
> Entscheidung der Autorin am 27.11.2026. Die Aussage in Abschnitt 7.1, realisierte Gewinne würden ausschließlich in der Transaktionshistorie angezeigt, gilt für die Portfolioübersicht, nicht für das Dashboard.

### 4.2 Deckungsgrad

Zudem ist auf dem Dashboard der Deckungsgrad zu sehen. Dieser zeigt an, zu welchem prozentualen Anteil die erwarteten monatlichen Netto-Dividendeneinnahmen die monatlichen Ausgaben des Benutzers abdecken.

Die Darstellung erfolgt mithilfe eines Fortschrittsbalkens. Dieser ist zunächst grau und wird entsprechend dem erreichten Deckungsgrad grün aufgefüllt. Zusätzlich wird der genaue Prozentwert angezeigt.

Übersteigen die Dividendeneinnahmen die monatlichen Ausgaben, bleibt der Balken vollständig grün. Der tatsächliche Prozentwert wird dennoch angezeigt und kann somit auch über 100 % liegen.


### 4.3 Portfolio-Performance

Auf dem Dashboard wird zusätzlich ein Liniendiagramm angezeigt, das die historische Wertentwicklung des gesamten Aktienportfolios veranschaulicht.

Für die Darstellung werden regelmäßig Momentaufnahmen (Snapshots) des aktuellen Portfoliowerts in der Datenbank gespeichert. Die Speicherung erfolgt einmal täglich sowie zusätzlich nach jedem Aktienkauf und Aktienverkauf, sofern der gesamte Portfoliowert anhand gültiger und ausreichend aktueller Aktienkurse ermittelt werden kann. Jede Momentaufnahme enthält den berechneten Portfoliowert und den dazugehörigen Zeitstempel.

Die historischen Portfoliowerte werden unabhängig von den historischen Aktienkursen gespeichert. Während die Portfoliowerte die individuelle Entwicklung des Benutzerportfolios dokumentieren, dienen die gespeicherten Aktienkurse der Darstellung der Kursentwicklung einzelner Unternehmen in der Aktienübersicht.

Kann der gesamte Portfoliowert nicht zuverlässig ermittelt werden, wird die betreffende Speicherung ausgelassen. Aktienkäufe und Aktienverkäufe bleiben für Aktien mit gültigen und ausreichend aktuellen Kursdaten weiterhin möglich.

### 4.4 Aktualisierung des Dashboards

Das Dashboard soll sich automatisch aktualisieren, sobald sich relevante Werte ändern. Der Benutzer muss die Seite dafür nicht manuell neu laden.

Eine Aktualisierung erfolgt beispielsweise bei:
- einem Aktienkauf oder -verkauf,
- einer Veränderung der aktuellen Aktienkurse,
- Änderungen an den monatlichen Ausgaben,
- Änderungen an relevanten Dividendeninformationen.

Die davon betroffenen Werte, wie das virtuelle Guthaben, der Depotwert, der Gewinn oder Verlust sowie der Deckungsgrad, werden automatisch neu berechnet und angezeigt.

## 5. Aktienübersicht

Die Aktienübersicht bietet dem Benutzer einen Überblick über die verfügbaren Aktien der DAX-Unternehmen. Sie dient dazu, sich über die aktuellen Aktienkurse sowie die Dividendeninformationen der einzelnen Unternehmen zu informieren und geeignete Aktien für das eigene Portfolio auszuwählen.

Die verfügbaren Aktien werden übersichtlich dargestellt. Dabei sollen sowohl die aktuelle Kursentwicklung als auch die wichtigsten Dividendenkennzahlen auf einen Blick erkennbar sein.

Die Aktienübersicht bildet außerdem die Grundlage für den Kauf von Aktien. Der Benutzer kann sich zunächst über die verfügbaren Unternehmen informieren und anschließend entscheiden, welche Aktien er seinem Portfolio hinzufügen möchte.

### 5.1 Angezeigte Aktieninformationen

Für jedes Unternehmen werden in der Aktienübersicht folgende Informationen angezeigt:

- **Unternehmensname:** Der vollständige Name des jeweiligen Unternehmens.
- **Aktienkürzel:** Das Börsenkürzel des Unternehmens
- **Aktueller Aktienkurs:** Der derzeit gültige Kurs der Aktie.
- **Kursveränderung:** Die Veränderung des Aktienkurses gegenüber dem vorherigen Schlusskurs. Sie wird sowohl als absoluter Betrag in Euro als auch prozentual dargestellt.
- **Dividende je Aktie:** Die jährliche Dividende, die ein Aktionär pro gehaltener Aktie erhält.
- **Dividendenrendite:** Das prozentuale Verhältnis zwischen der jährlichen Dividende je Aktie und dem aktuellen Aktienkurs.

Die Dividendeninformationen werden als jährliche Werte angegeben, damit die Unternehmen unabhängig von ihrem jeweiligen Ausschüttungsrhythmus miteinander verglichen werden können.

> **Ergänzung vom 27.11.2026 (Einschränkung der Datenquelle):** Die Auswertung der
> Detailseiten von TraderFox ergab, dass dort je Geschäftsjahr nur eine
> **Dividendenrendite in Prozent** angegeben wird. Ein Eurobetrag je Aktie und ein
> Ausschüttungsrhythmus werden nicht bereitgestellt. Daher gilt in der Umsetzung:
>
> - Die jährliche Dividende je Aktie ist eine **Näherung**: aktueller Kurs ×
>   neueste bekannte Jahresrendite. Sie ist keine Ankündigung des Unternehmens.
> - Der **Ausschüttungsrhythmus** ist nicht verfügbar und wird als unbekannt
>   (Gedankenstrich) dargestellt.
> - Renditen über 15 % gelten als Datenfehler und werden nicht übernommen.
> - Eine fehlende Rendite bleibt **unbekannt** und wird nie als 0 € gewertet.
>
> Entscheidung der Autorin am 27.11.2026. Details: `6-test_und_inbetriebnahme.md`,
> Kapitel 8.

### 5.2 Such- und Sortierfunktion

Die Aktienübersicht verfügt über eine Suchleiste, mit der der Benutzer gezielt nach Unternehmen oder Aktienkürzeln suchen kann.

Zusätzlich können die angezeigten Aktien nach verschiedenen Kriterien sortiert werden:
- Unternehmensname (alphabetisch auf- oder absteigend)
- Aktueller Aktienkurs (auf- oder absteigend)
- Kursveränderung (auf- oder absteigend)
- Dividendenrendite (auf- oder absteigend)

Die Such- und Sortierfunktionen dienen dazu, dem Benutzer die Orientierung innerhalb der verfügbaren Aktien zu erleichtern.

### 5.3 Aktualisierung der Aktieninformationen

Die Aktieninformationen sollen automatisch aktualisiert werden, damit dem Benutzer möglichst aktuelle Daten zur Verfügung stehen.

Die Aktualisierung der Aktienkurse erfolgt grundsätzlich alle 20 Sekunden. Dies gilt auch außerhalb der regulären Börsenöffnungszeiten, da sich Kursinformationen beispielsweise durch nachträglich verfügbare Daten verändern können.

Neben den Aktienkursen sollen auch die Dividendeninformationen regelmäßig überprüft und bei Bedarf aktualisiert werden. Die Aktualisierung kann häufiger erfolgen, wenn dies sinnvoll ist und neue Informationen verfügbar sind.

Sollten beim Abrufen keine neuen Kursdaten verfügbar sein oder sollte die Aktualisierung vorübergehend fehlschlagen, wird weiterhin der zuletzt erfolgreich abgerufene Aktienkurs angezeigt. Dadurch wird verhindert, dass dem Benutzer aufgrund eines fehlgeschlagenen Datenabrufs keine Kursinformationen zur Verfügung stehen.

### 5.4 Darstellung der Aktien und Kursdiagramme

Die Aktienübersicht wird in Form einer Tabelle dargestellt. Jede verfügbare Aktie erhält eine eigene Zeile, in der die zuvor festgelegten Aktieninformationen übersichtlich angezeigt werden. Dadurch kann der Benutzer die verschiedenen Unternehmen miteinander vergleichen.

Zusätzlich besteht die Möglichkeit, eine oder mehrere Aktien auszuwählen. Für die ausgewählten Aktien werden unterhalb der Tabelle zwei Kursdiagramme angezeigt.

**Prozentuale Kursentwicklung:**

Das erste Diagramm zeigt die prozentuale Kursentwicklung der ausgewählten Aktien. Dadurch können verschiedene Unternehmen unabhängig von ihrem ursprünglichen Aktienkurs miteinander verglichen werden. Der Benutzer kann erkennen, welche Aktie sich innerhalb des gewählten Zeitraums besser oder schlechter entwickelt hat.

**Aktienkurse in Euro:**

Direkt unterhalb des prozentualen Diagramms befindet sich ein weiteres Diagramm. Dieses zeigt die tatsächlichen Aktienkurse der ausgewählten Unternehmen in Euro. Dadurch kann der Benutzer die konkreten Kursverläufe nachvollziehen.

Für beide Diagramme steht eine gemeinsame Zeitraum-Auswahl zur Verfügung. Folgende Zeiträume können ausgewählt werden:

- 1 Woche
- 1 Monat
- 6 Monate
- 1 Jahr

Die Diagramme verfügen über eine Legende, anhand derer die einzelnen Linien den jeweiligen Unternehmen zugeordnet werden können. Beim Darüberfahren mit der Maus werden zusätzlich die genauen Kurswerte zum entsprechenden Zeitpunkt angezeigt.

Außerdem wird der Zeitpunkt der letzten Aktualisierung der Aktieninformationen sichtbar dargestellt.

Die beiden Diagramme dienen dazu, die Kursentwicklung einzelner Aktien besser nachvollziehen und verschiedene Unternehmen miteinander vergleichen zu können.

## 6. Aktien kaufen und verkaufen

DividendLife ermöglicht es dem Benutzer, Aktien zu kaufen und zu verkaufen. Die Transaktionen erfolgen mit virtuellem Geld und wirken sich unmittelbar auf das persönliche Guthaben und das Portfolio des jeweiligen Benutzers aus.

Für den Kauf und Verkauf von Aktien wird jeweils eine separate Seite bereitgestellt, auf der der Benutzer seine Transaktion überprüfen und bestätigen kann.


### 6.1 Aktien kaufen

Um eine Aktie zu kaufen, wählt der Benutzer zunächst das gewünschte Unternehmen in der Aktienübersicht aus. Die Auswahl erfolgt auf dieselbe Weise wie bei der Auswahl einer Aktie für die Kursdiagramme.

Über den Button „Kaufen“ gelangt der Benutzer auf eine separate Kaufseite. Der Name der ausgewählten Aktie ist dort bereits eingetragen. Zusätzlich werden der aktuelle Preis pro Aktie sowie ein Eingabefeld für die gewünschte Anzahl angezeigt. Sobald der Benutzer die Anzahl der Aktien eingibt, wird der Gesamtpreis automatisch berechnet und angezeigt. Dabei können ausschließlich ganze Aktien erworben werden. Vor der endgültigen Durchführung überprüft der Benutzer seine Eingaben und bestätigt den Kauf.

Bei der endgültigen Kaufbestätigung wird der Aktienkurs erneut abgerufen. Schlägt der Abruf fehl, wird die Transaktion nicht durchgeführt. Der Benutzer erhält eine entsprechende Fehlermeldung.
Hat sich der Kurs gegenüber dem zuletzt vom Benutzer bestätigten Kurs verändert, werden der aktualisierte Preis pro Aktie und der neue Gesamtpreis angezeigt. Der Benutzer muss den Kauf mit dem aktualisierten Preis erneut bestätigen.

Anschließend prüft das System, ob das virtuelle Guthaben für den Kauf ausreicht.

- Bei ausreichendem Guthaben wird der Kauf ausgeführt. Der Kaufpreis wird vom virtuellen Guthaben abgezogen und die gekauften Aktien werden dem Portfolio hinzugefügt. Dabei fallen keine zusätzlichen Kaufgebühren an.
- Reicht das Guthaben nicht aus, wird der Kauf abgelehnt. Der Benutzer erhält eine entsprechende Fehlermeldung.

Bei einer abgelehnten Transaktion bleiben das virtuelle Guthaben und das Portfolio unverändert.
Nach einem erfolgreichen Kauf erscheint eine Bestätigungsmeldung. Zusätzlich wird ein Button „Zum Portfolio“ angezeigt, über den der Benutzer direkt zu seinem aktualisierten Portfolio gelangt.


### 6.2 Aktien verkaufen

Der Verkauf von Aktien erfolgt über das persönliche Portfolio. Der Benutzer wählt dort die Aktie aus, die er verkaufen möchte, und gelangt über den Button „Verkaufen“ auf eine separate Verkaufsseite.

Auf dieser Seite werden folgende Informationen angezeigt:

- Name der Aktie
- Aktueller Aktienkurs
- Vorhandener Aktienbestand
- Einzelne Kaufpositionen mit Kaufdatum, Anzahl und ursprünglichem Kaufpreis pro Aktie

Der Benutzer kann anschließend auswählen, aus welcher Kaufposition er Aktien verkaufen möchte und wie viele Aktien davon verkauft werden sollen. Dabei ist auch ein teilweiser Verkauf einer Kaufposition möglich. Es können jedoch nur tatsächlich vorhandene Aktien verkauft werden.

Der voraussichtliche Verkaufserlös wird automatisch anhand des aktuellen Aktienkurses berechnet und angezeigt. Vor der endgültigen Durchführung überprüft der Benutzer seine Eingaben und bestätigt den Verkauf. Bei der endgültigen Verkaufsbestätigung wird der Aktienkurs erneut abgerufen. Schlägt der Abruf fehl, wird die Transaktion nicht durchgeführt. Der Benutzer erhält eine entsprechende Fehlermeldung.
Hat sich der Kurs gegenüber dem zuletzt vom Benutzer bestätigten Kurs verändert, werden der aktualisierte Preis pro Aktie und der neue Verkaufserlös angezeigt. Der Benutzer muss den Verkauf mit dem aktualisierten Preis erneut bestätigen.

Anschließend prüft das System, ob die gewünschte Anzahl an Aktien in der ausgewählten Kaufposition vorhanden ist.

- Ist ausreichend Bestand vorhanden, wird der Verkauf zum aktuellen Aktienkurs ausgeführt. Der Verkaufserlös wird dem virtuellen Guthaben gutgeschrieben und der Bestand der entsprechenden Kaufposition reduziert. Dabei fallen keine zusätzlichen Verkaufsgebühren an.
- Ist nicht ausreichend Bestand vorhanden, wird der Verkauf abgelehnt. Der Benutzer erhält eine entsprechende Fehlermeldung.

Bei einer abgelehnten Transaktion bleiben das Portfolio und das virtuelle Guthaben unverändert.

**Berechnung des realisierten Gewinns oder Verlusts:**

Jeder Aktienkauf wird als eigenständige Kaufposition gespeichert. Dadurch bleiben das jeweilige Kaufdatum, die gekaufte Anzahl und der ursprüngliche Kaufpreis nachvollziehbar.
Der Gewinn oder Verlust wird für die tatsächlich verkauften Aktien anhand ihres ursprünglichen Kaufpreises und des aktuellen Verkaufspreises berechnet.
Beispiel:
- Kauf von 5 Aktien zu je 100 € = 500 € ursprünglicher Kaufpreis.
- Verkauf von 3 dieser Aktien zu je 130 € = 390 € Verkaufserlös.
- Realisierter Gewinn = 90 €.

Die nicht verkauften Aktien verbleiben in ihrer ursprünglichen Kaufposition im Portfolio.
Nach einem erfolgreichen Verkauf erscheint eine Bestätigungsmeldung, die zusätzlich über den erzielten Gewinn oder Verlust informiert. Über den Button „Zum Portfolio“ gelangt der Benutzer direkt zu seinem aktualisierten Portfolio.


## 7. Portfolioverwaltung

Das Portfolio bietet dem Benutzer eine Übersicht über seine aktuell gehaltenen Aktien und deren Wertentwicklung. Alle gekauften Aktien werden dem jeweiligen Benutzerkonto zugeordnet und dauerhaft gespeichert.

Das Portfolio ist in drei separate Unterbereiche gegliedert:

1. Portfolioübersicht
2. Dividenden
3. Transaktionshistorie

Durch diese Aufteilung bleiben die einzelnen Bereiche übersichtlich und die verschiedenen Informationen können getrennt voneinander betrachtet werden.

### 7.1 Portfolioübersicht

Auf der Hauptseite des Portfolios werden die gehaltenen Aktien zunächst zusammengefasst nach Unternehmen angezeigt. Dadurch erhält der Benutzer einen übersichtlichen Einblick in seinen aktuellen Aktienbestand.

Für jedes Unternehmen werden folgende Informationen angezeigt:

- **Unternehmensname:** Name des Unternehmens.
- **Aktienkürzel:** Börsenkürzel des Unternehmens.
- **Gesamtanzahl:** Anzahl aller aktuell gehaltenen Aktien des jeweiligen Unternehmens.
- **Aktueller Aktienkurs:** Aktueller Preis pro Aktie.
- **Gesamter Einkaufswert:** Ursprünglicher Kaufwert aller noch gehaltenen Aktien.
- **Aktueller Gesamtwert:** Aktueller Wert aller gehaltenen Aktien des Unternehmens.
- **Gewinn / Verlust:** Nicht realisierter Gewinn oder Verlust in Euro und Prozent.

Durch Anklicken eines Unternehmens können die einzelnen Kaufpositionen aufgeklappt werden. Dadurch bleiben die ursprünglichen Käufe nachvollziehbar.

Jede Kaufposition enthält folgende Informationen:
- Kaufdatum
- Ursprünglich gekaufte Aktienanzahl
- Ursprünglicher Kaufpreis pro Aktie
- Ursprünglicher Gesamtkaufpreis
- Aktueller Wert der noch gehaltenen Aktien
- Nicht realisierter Gewinn oder Verlust in Euro und Prozent
- Verbleibende Aktienanzahl

Jeder Aktienkauf wird als eigenständige Kaufposition behandelt. Werden Aktien desselben Unternehmens zu unterschiedlichen Zeitpunkten und Preisen gekauft, bleiben diese Käufe getrennt voneinander gespeichert.

Die Portfolioübersicht zeigt ausschließlich die aktuell gehaltenen Aktien und deren nicht realisierte Gewinne und Verluste. Bereits realisierte Gewinne und Verluste aus abgeschlossenen Verkäufen werden ausschließlich in der Transaktionshistorie angezeigt.

#### 7.1.1 Such-, Sortier- und Filterfunktionen der Portfolioübersicht

Damit der Benutzer auch bei einem größeren Portfolio den Überblick behält, werden für die Portfolioübersicht zusätzliche Such-, Sortier- und Filterfunktionen bereitgestellt.

**Suchfunktion:**

Der Benutzer kann gezielt nach einem Unternehmen suchen. Die Suche erfolgt anhand des Unternehmensnamens oder des Aktienkürzels.

**Sortierfunktion:**

Die angezeigten Unternehmen können nach folgenden Kriterien sortiert werden:

- Unternehmensname (alphabetisch auf- oder absteigend)
- Aktueller Gesamtwert des Aktienbestands (auf- oder absteigend)
- Nicht realisierter Gewinn oder Verlust (höchster oder niedrigster Wert zuerst)
- Dividendenrendite (auf- oder absteigend)

**Filterfunktion:**

Zusätzlich kann der Benutzer sein Portfolio nach der aktuellen Wertentwicklung filtern:

- Nur Aktien mit einem nicht realisierten Gewinn anzeigen.
- Nur Aktien mit einem nicht realisierten Verlust anzeigen.
- Alle gehaltenen Aktien anzeigen.

Die Such-, Sortier- und Filterfunktionen verändern weder den tatsächlichen Aktienbestand noch die gespeicherten Transaktionen. Sie beeinflussen ausschließlich die Darstellung der Portfolioübersicht.

### 7.2 Dividenden

Die Dividendenübersicht wird als eigenständiger Unterbereich innerhalb des Portfolios umgesetzt.

Sie bietet dem Benutzer einen Überblick über die erwarteten Dividendeneinnahmen seiner aktuell gehaltenen Aktien.

Dabei werden folgende Informationen angezeigt:

- **Erwartete jährliche Brutto-Dividenden:** Gesamte erwartete Dividendeneinnahmen vor Abzug der Steuern.
- **Erwartete jährliche Netto-Dividenden:** Erwartete Dividendeneinnahmen nach Abzug der festgelegten 30 % Steuern.
- **Erwartete monatliche Netto-Dividenden:** Durchschnittliche monatliche Dividendeneinnahmen nach Steuern.
- **Dividendenbeitrag je Unternehmen:** Anzeige, welchen Anteil die einzelnen Unternehmen zu den gesamten Dividendeneinnahmen beitragen.
- **Ausschüttungsrhythmus:** Information darüber, ob ein Unternehmen seine Dividenden beispielsweise jährlich, halbjährlich oder vierteljährlich ausschüttet.

Der Benutzer kann zwischen drei verschiedenen Darstellungsformen wechseln:

- Monatliche Darstellung
- Vierteljährliche Darstellung
- Jährliche Darstellung

Dadurch kann der Benutzer nachvollziehen, wie sich seine erwarteten Dividendeneinnahmen über die verschiedenen Zeiträume verteilen.

### 7.3 Transaktionshistorie

Die Transaktionshistorie wird ebenfalls als eigenständiger Unterbereich innerhalb des Portfolios umgesetzt. Sie dient dazu, sämtliche bisherigen Aktienkäufe und -verkäufe des Benutzers nachvollziehbar darzustellen.

Für jede Transaktion werden folgende Informationen gespeichert und angezeigt:

- Unternehmensname und Aktienkürzel
- Art der Transaktion (Kauf oder Verkauf)
- Datum und Uhrzeit der Transaktion
- Anzahl der gekauften oder verkauften Aktien
- Ausgeführter Aktienkurs
- Gesamtbetrag der Transaktion
- Bei Verkäufen: Realisierter Gewinn oder Verlust in Euro und Prozent

Die Transaktionshistorie ermöglicht es dem Benutzer, seine bisherigen Investitionsentscheidungen nachzuvollziehen und die Entwicklung seines Portfolios rückblickend zu betrachten.

**Such- und Filterfunktionen:**

Damit die Transaktionshistorie auch bei einer größeren Anzahl an Transaktionen übersichtlich bleibt, werden folgende Funktionen bereitgestellt:

- Suche nach Unternehmensname oder Aktienkürzel.
- Filterung nach der Art der Transaktion (Kauf oder Verkauf).
- Filterung nach einem bestimmten Zeitraum beziehungsweise Datum.
- Sortierung nach Datum (neueste oder älteste Transaktionen zuerst).

Die Transaktionshistorie enthält sowohl die bisherigen Käufe als auch die abgeschlossenen Verkäufe. Realisierte Gewinne und Verluste werden ausschließlich in diesem Bereich ausgewiesen und nicht zusätzlich in der aktuellen Portfolioübersicht dargestellt.

## 8. Einstellungen und Ausgabenkonfiguration

### 8.1 Monatliche Ausgaben

In den Einstellungen kann der Benutzer seine regelmäßigen monatlichen Ausgaben individuell konfigurieren. Die Ausgabenkategorien können dabei vollständig selbst benannt werden. Beispiele hierfür sind Miete, Lebensmittel, Versicherungen oder Freizeit.

Für jede Ausgabenkategorie kann ein monatlicher Betrag hinterlegt werden. Es werden ausschließlich regelmäßige monatliche Ausgaben berücksichtigt. Einmalige Ausgaben können nicht eingetragen werden.

Der Benutzer hat jederzeit die Möglichkeit, neue Ausgabenkategorien hinzuzufügen, bestehende Einträge zu bearbeiten oder nicht mehr benötigte Ausgaben zu löschen. Alle Änderungen werden unmittelbar gespeichert. Der neue Gesamtbetrag der monatlichen Ausgaben fließt direkt in die Berechnung des aktuellen Deckungsgrads ein. Änderungen an den monatlichen Ausgaben wirken sich dabei ausschließlich auf zukünftige Berechnungen aus. Bereits gespeicherte historische Daten werden dadurch nicht rückwirkend verändert.

### 8.2 Persönliche Daten

Unter den Einstellungen kann der Benutzer seine bei der Registrierung angegebenen persönlichen Daten einsehen. Dazu gehören der vollständige Name und das Geburtsdatum.
Der vollständige Name kann nachträglich bearbeitet und geändert werden. Das Geburtsdatum bleibt hingegen unveränderlich und kann nach der Registrierung nicht mehr angepasst werden.
Änderungen am Namen werden unmittelbar gespeichert und dem jeweiligen Benutzerkonto zugeordnet.

### 8.3 Passwort ändern

Unter den Einstellungen hat der Benutzer die Möglichkeit, sein bestehendes Passwort zu ändern. Dafür muss zunächst das bisherige Passwort eingegeben werden. Anschließend gibt der Benutzer sein gewünschtes neues Passwort ein und wiederholt die Eingabe zur Bestätigung.

Das System überprüft, ob das bisherige Passwort korrekt eingegeben wurde und beide Eingaben des neuen Passworts übereinstimmen. Nur wenn beide Bedingungen erfüllt sind, wird das bisherige Passwort durch das neue Passwort ersetzt. Andernfalls erhält der Benutzer eine entsprechende Fehlermeldung und das bisherige Passwort bleibt unverändert.

### 8.4 Änderungen und Speicherung

Änderungen an den Einstellungen werden unmittelbar gespeichert. Dies betrifft insbesondere Änderungen an den monatlichen Ausgaben, am persönlichen Namen sowie am Passwort.

Nach einer erfolgreichen Änderung werden die neuen Daten dauerhaft dem jeweiligen Benutzerkonto zugeordnet. Der Benutzer erhält eine entsprechende Rückmeldung, wenn eine Änderung erfolgreich gespeichert wurde.
Schlägt eine Änderung fehl, beispielsweise aufgrund eines falsch eingegebenen bisherigen Passworts, bleiben die zuvor gespeicherten Daten unverändert.


## 9. Dividendenberechnung

DividendLife berechnet die erwarteten Dividendeneinnahmen des Benutzers anhand seiner aktuell gehaltenen Aktien. Die Berechnung dient dazu, die möglichen Einnahmen aus dem Portfolio darzustellen und den Deckungsgrad der monatlichen Ausgaben zu ermitteln.

### 9.1 Grundlage der Dividendenberechnung

Die Berechnung basiert auf der Anzahl der aktuell gehaltenen Aktien und der jeweiligen jährlichen Dividende pro Aktie.

Für jedes Unternehmen werden die erwarteten jährlichen Brutto-Dividenden berechnet, indem die Anzahl der gehaltenen Aktien mit der jährlichen Dividende pro Aktie multipliziert wird. Die Dividendeneinnahmen aller gehaltenen Unternehmen werden anschließend addiert.

Aktien, die keine Dividende ausschütten, bleiben weiterhin kaufbar und werden im Portfolio angezeigt. Für die Dividendenberechnung wird bei diesen Aktien ein Wert von 0 € berücksichtigt.

### 9.2 Berücksichtigung der Steuern

Von den erwarteten Brutto-Dividenden werden pauschal 30 % Steuern abgezogen. Dieser Steuersatz wird innerhalb der Simulation einheitlich verwendet.
Die verbleibenden 70 % entsprechen den erwarteten Netto-Dividenden.

### 9.3 Monatliche, vierteljährliche und jährliche Darstellung

Der Benutzer kann zwischen einer monatlichen, vierteljährlichen und jährlichen Darstellung seiner erwarteten Dividendeneinnahmen wechseln.

Die Berechnung erfolgt folgendermaßen:

- Monatlich: Jährliche Netto-Dividenden / 12
- Vierteljährlich: Jährliche Netto-Dividenden / 4
- Jährlich: Gesamte jährliche Netto-Dividenden

Die gleichmäßige Verteilung ermöglicht einen vergleichbaren monatlichen Durchschnitt und erleichtert die Berechnung des Deckungsgrads.

Die dargestellten Beträge sind rechnerische Durchschnittswerte und entsprechen nicht zwingend den tatsächlichen Ausschüttungszeitpunkten der Unternehmen.

### 9.4 Aktualisierung der Dividendeneinnahmen

Die erwarteten Dividendeneinnahmen werden automatisch neu berechnet, sobald sich der Aktienbestand oder relevante Dividendeninformationen verändern.

Dies betrifft insbesondere:

- Den Kauf zusätzlicher Aktien.
- Den vollständigen oder teilweisen Verkauf vorhandener Aktien.
- Die Erhöhung oder Senkung der Dividende eines Unternehmens.
- Die vollständige Streichung einer Dividendenausschüttung.

Für die Berechnung werden jeweils die neuesten verfügbaren Dividendeninformationen verwendet.

Sind für einzelne gehaltene Aktien keine aktuellen Dividendeninformationen verfügbar, werden die zuletzt erfolgreich abgerufenen Informationen verwendet und entsprechend gekennzeichnet.
Sind für mindestens eine gehaltene Aktie keine bisherigen Dividendeninformationen vorhanden, können die gesamten erwarteten Dividendeneinnahmen nicht zuverlässig berechnet werden. Die bekannten Dividendeneinnahmen einzelner Unternehmen werden weiterhin angezeigt.

### 9.5 Behandlung der Dividendeneinnahmen

Die berechneten Dividenden dienen ausschließlich der Darstellung der erwarteten Einnahmen innerhalb der Simulation.Es erfolgt keine tatsächliche Gutschrift der Dividenden auf das virtuelle Guthaben des Benutzers.

Die Dividendeneinnahmen werden stattdessen verwendet, um die mögliche finanzielle Unabhängigkeit des Benutzers anhand des Deckungsgrads zu bewerten.


## 10. Deckungsgrad

Der Deckungsgrad ist eine zentrale Kennzahl von DividendLife. Die grundlegende Berechnung und grafische Darstellung wurden bereits in Abschnitt 4.2 beschrieben.

Der Deckungsgrad wird dabei mit zwei Nachkommastellen angezeigt. Rechnerische Zwischenergebnisse werden nicht vorzeitig gerundet, um Rundungsfehler zu vermeiden.

### 10.1 Sonderfälle

Sind keine monatlichen Ausgaben hinterlegt oder beträgt deren Gesamtsumme 0€, kann kein Deckungsgrad berechnet werden.

In diesem Fall bleibt der Fortschrittsbalken vollständig grau. Anstelle eines Prozentwerts erscheint der Hinweis, dass bitte monatliche Ausgaben hinterlegen werden sollen.

Sind monatliche Ausgaben vorhanden, aber keine Dividendeneinnahmen zu erwarten, beträgt der Deckungsgrad 0,00 %.

### 10.2 Aktualisierung des Deckungsgrads

Der Deckungsgrad wird automatisch neu berechnet, sobald sich die erwarteten monatlichen Netto-Dividendeneinnahmen oder die monatlichen Ausgaben verändern.


## 11. Externe Kursdaten und Aktualisierung

DividendLife verwendet ausschließlich die Webseite TraderFox als externe Datenquelle für Aktien- und Dividendeninformationen der DAX-Unternehmen.


URL: [TraderFox – DAX-Realtimekurse](https://markets.traderfox.com/realtimekurse/6549-dax/)


Die Daten werden automatisiert abgerufen und innerhalb von DividendLife weiterverarbeitet. Weitere externe Datenquellen sind nicht vorgesehen.

### 11.1 Datenabruf und eigene Berechnungen

Die von DividendLife benötigten Informationen werden in extern bezogene Daten, intern erfasste Daten und intern berechnete Werte unterteilt.

**Extern bezogene Daten von TraderFox:**

- Unternehmensname
- Aktienkürzel
- Aktueller Aktienkurs
- Vorheriger Schlusskurs
- Jährliche Dividende je Aktie
- Ausschüttungsrhythmus

**Interne Daten:**

- Jährliche Dividende je Aktie als Näherung (Kurs × Jahresrendite)

- Historische Aktienkurse durch regelmäßige Speicherung der abgerufenen Aktienkurse mit Zeitstempel
- Kursveränderung in Euro und Prozent
- Dividendenrendite
- Prozentuale historische Kursentwicklung
- Aktueller Portfoliowert
- Realisierte und nicht realisierte Gewinne und Verluste
- Erwartete Brutto- und Netto-Dividendeneinnahmen
- Deckungsgrad

Die extern bezogenen und intern erfassten Daten dienen als Grundlage für die eigenen Berechnungen innerhalb von DividendLife. Dadurch wird ein wesentlicher Teil der Anwendungslogik eigenständig in Python umgesetzt.


### 11.2 Zentrale Aktualisierung

Der Abruf und die Aktualisierung der externen Aktieninformationen erfolgen zentral über das Backend von DividendLife.

Die aktuellen Aktienkurse werden alle 20 Sekunden von TraderFox abgerufen und anschließend allen angemeldeten Benutzern zur Verfügung gestellt.

Dadurch wird vermieden, dass für jeden Benutzer separate Anfragen an die externe Datenquelle gesendet werden. Dies reduziert die Anzahl der benötigten Datenabrufe und die Belastung des Systems.

Während die allgemeinen Aktieninformationen für alle Benutzer identisch sind, werden die persönlichen Portfoliowerte, Gewinne und Verluste, Dividendeneinnahmen sowie der Deckungsgrad individuell anhand des jeweiligen Benutzerkontos berechnet.

**Schaubild: Zentraler Datenabruf**

```mermaid
flowchart TD
    U1["Benutzer 1"]
    U2["Benutzer 2"]
    U3["Benutzer 3"]
    B["Zentrales Backend"]
    T["TraderFox"]

    U1 <-->|"Aktieninformationen"| B
    U2 <-->|"Aktieninformationen"| B
    U3 <-->|"Aktieninformationen"| B

    B -->|"Zentraler Abruf alle 20 Sekunden"| T
    T -->|"Aktuelle Kursdaten"| B

    classDef frontend fill:#2563eb,color:#fff,stroke:#1d4ed8
    classDef backend fill:#16a34a,color:#fff,stroke:#15803d
    classDef extern fill:#9333ea,color:#fff,stroke:#7e22ce

    class U1,U2,U3 frontend
    class B backend
    class T extern
```

**Legende:**

- Blau: Benutzer beziehungsweise Frontend
- Grün: Backend von DividendLife
- Lila: Externe Datenquelle
- Pfeile: Kommunikation und Datenaustausch

### 11.3 Historische Kursdaten

Da über die verwendete externe Datenquelle keine historischen Aktienkurse bezogen werden, baut DividendLife eine eigene Kurshistorie auf. Da die Kurshistorie selbst aufgebaut wird, stehen ausschließlich Daten ab Beginn der eigenen Datenerfassung zur Verfügung. Ist das Backend ausgeschaltet, können während dieses Zeitraums keine neuen Kursdaten gespeichert werden.

Hierfür werden die aktuellen Aktienkurse aller DAX-Unternehmen zweimal täglich an Handelstagen in der Datenbank gespeichert. Die Speicherung erfolgt um 09:00 Uhr und um 17:30 Uhr. 
Wird ein vorgesehener Speicherzeitpunkt aufgrund eines ausgeschalteten Backends verpasst, wird die Speicherung beim nächsten Start am selben Handelstag nachgeholt. Hierfür werden die zu diesem Zeitpunkt aktuell verfügbaren Aktienkurse mit dem tatsächlichen Zeitstempel gespeichert.

Das System überprüft, ob die entsprechende Speicherung bereits erfolgt ist, um doppelte Einträge durch mehrfache Neustarts des Backends zu vermeiden. 

Jeder gespeicherte Datensatz enthält dabei den Aktienkürzel, den Aktienkurs in Euro, sowie das Datum und die Uhrzeit der Speicherung. Die historischen Aktienkurse werden zentral gespeichert und stehen allen Benutzern zur Verfügung. Die zweimal tägliche Speicherung ermöglicht einen Überblick über die längerfristige Kursentwicklung, ohne unnötig große Datenmengen zu erzeugen.

Die gespeicherten Kursdaten bilden die Grundlage für die beiden Kursdiagramme in der Aktienübersicht. Die prozentuale Kursentwicklung wird anhand der gespeicherten Aktienkurse eigenständig berechnet.

Die regelmäßige Speicherung der historischen Aktienkurse erfolgt unabhängig von der Aktualisierung der aktuellen Aktienkurse, die weiterhin alle 20 Sekunden stattfindet.

### 11.4 Zwischenspeicherung

Die zuletzt erfolgreich abgerufenen Aktieninformationen werden in der Datenbank gespeichert. Bei jeder erfolgreichen Aktualisierung werden die bisherigen aktuellen Werte durch die neu abgerufenen Werte ersetzt.

Dadurch stehen die zuletzt bekannten Aktieninformationen auch nach einem Neustart des Backends weiterhin zur Verfügung.

Die Speicherung der aktuellen Aktieninformationen erfolgt unabhängig von der Speicherung der historischen Kursdaten. Während die aktuellen Werte regelmäßig überschrieben werden, werden bei der historischen Datenerfassung neue Datensätze hinzugefügt.

Zusätzlich wird der Zeitpunkt der letzten erfolgreichen Aktualisierung gespeichert.


### 11.5 Fehler beim Datenabruf

Sollte die externe Datenquelle vorübergehend nicht erreichbar sein oder ein Datenabruf fehlschlagen, verwendet DividendLife die zuletzt erfolgreich abgerufenen und in der Datenbank gespeicherten Aktieninformationen für die Anzeige und die darauf basierenden Berechnungen. Der Benutzer erhält einen entsprechenden Hinweis, dass die angezeigten Aktieninformationen möglicherweise nicht mehr aktuell sind.

Bei einem teilweise fehlgeschlagenen Datenabruf werden die erfolgreich abgerufenen Aktieninformationen weiterhin aktualisiert. Aktienkäufe und Aktienverkäufe bleiben für Aktien mit gültigen und ausreichend aktuellen Kursdaten möglich. Lediglich für Aktien ohne gültige aktuelle Kursdaten werden die Kauf- und Verkaufsfunktionen deaktiviert. Alle anderen Funktionen der Anwendung bleiben weiterhin nutzbar. Sobald für eine betroffene Aktie erneut gültige Kursdaten erfolgreich abgerufen wurden, werden die Aktieninformationen automatisch aktualisiert und die zugehörigen Kauf- und Verkaufsfunktionen wieder ermöglicht.


## 12. Sonderfälle und Fehlerbehandlung

DividendLife überprüft Benutzereingaben und berücksichtigt mögliche Sonderfälle, um fehlerhafte Berechnungen, ungültige Transaktionen und inkonsistente Daten zu vermeiden.

Bereits in den vorherigen Abschnitten beschriebene Sonderfälle werden an dieser Stelle nicht erneut aufgeführt.

### 12.1 Überprüfung von Benutzereingaben

Alle Benutzereingaben werden vor ihrer Verarbeitung auf Gültigkeit überprüft. Dabei gelten folgende Anforderungen:

**Vollständiger Name:**

- Mindestens 2 und maximal 100 Zeichen.
- Buchstaben, Umlaute, Leerzeichen, Bindestriche und Apostrophe sind erlaubt.
- Zahlen sind nicht erlaubt.
- Die Eingabe darf nicht leer sein.

**Geburtsdatum:**

- Es muss ein gültiges Kalenderdatum angegeben werden.
- Das Geburtsdatum darf nicht in der Zukunft liegen.
- Die Eingabe erfolgt über eine Datumsauswahl.
- Es wird kein Mindestalter vorausgesetzt.

**Benutzername:**

- Mindestens 3 und maximal 30 Zeichen.
- Groß- und Kleinbuchstaben, Zahlen, Unterstriche und Bindestriche sind erlaubt.
- Leerzeichen und andere Sonderzeichen sind nicht erlaubt.
- Jeder Benutzername muss eindeutig sein.
- Bei der Überprüfung der Eindeutigkeit wird nicht zwischen Groß- und Kleinschreibung unterschieden.

**Passwort:**

- Mindestens 8 Zeichen.
- Mindestens ein Großbuchstabe.
- Mindestens ein Kleinbuchstabe.
- Mindestens eine Zahl.
- Mindestens ein Sonderzeichen.

Diese Anforderungen gelten sowohl bei der Registrierung als auch bei einer späteren Passwortänderung.

**Ausgabenbezeichnung:**

- Mindestens 1 und maximal 100 Zeichen.
- Groß- und Kleinbuchstaben einschließlich Umlauten, Zahlen und Leerzeichen sind erlaubt.
- Sonderzeichen sind nicht erlaubt.
- Die Eingabe darf weder leer sein noch ausschließlich aus Leerzeichen bestehen.
- Leerzeichen am Anfang und Ende der Ausgabenbezeichnung werden automatisch entfernt.
- Jede Ausgabenbezeichnung darf pro Benutzer nur einmal vorkommen.
- Bei der Überprüfung der Eindeutigkeit wird zwischen Groß- und Kleinschreibung unterschieden.


**Monatlicher Ausgabenbetrag:**

- Der Betrag muss größer als 0 € sein.
- Es sind maximal zwei Nachkommastellen erlaubt.
- Negative Beträge und Buchstaben sind nicht erlaubt.
- Es wird keine fachliche Obergrenze für den Ausgabenbetrag festgelegt.

**Aktienanzahl:**

- Es sind ausschließlich positive ganze Zahlen erlaubt.
- Die Mindestanzahl beträgt eine Aktie.
- Beim Kauf wird die maximal mögliche Aktienanzahl durch das verfügbare virtuelle Guthaben begrenzt.
- Beim Verkauf wird die maximal mögliche Aktienanzahl durch den verfügbaren Bestand der ausgewählten Kaufposition begrenzt.
- Die maximal kaufbare beziehungsweise verkaufbare Aktienanzahl wird auf der entsprechenden Seite angezeigt.

Ungültige Eingaben werden nicht verarbeitet. Der Benutzer erhält eine verständliche Fehlermeldung und kann seine Eingabe korrigieren.

Die Überprüfung der Eingaben erfolgt sowohl im Frontend als auch im Backend.

### 12.2 Fehlende Daten und leere Ansichten

Sind für einen Bereich der Anwendung noch keine Daten vorhanden, wird dem Benutzer eine entsprechende Meldung angezeigt.

Folgende Situationen werden berücksichtigt:

| Situation | Darstellung |
|---|---|
| Keine Aktien im Portfolio | Hinweis und Button zur Aktienübersicht |
| Keine bisherigen Transaktionen | Hinweis auf fehlende Transaktionen |
| Keine monatlichen Ausgaben | Hinweis und Button zum Hinzufügen von Ausgaben |
| Keine gehaltenen Aktien | Depotwert und Gewinn/Verlust von 0,00 € |
| Keine erwarteten Dividenden | Dividendeneinnahmen von 0,00 € |
| Keine historischen Aktienkurse | Hinweis auf fehlende Kursdaten für den ausgewählten Zeitraum |
| Keine historischen Portfoliowerte | Hinweis auf fehlende Daten zur Portfolioentwicklung |
| Keine Such- oder Filterergebnisse | Hinweis, dass keine passenden Einträge gefunden wurden |
| Keine Aktieninformationen beim erstmaligen Systemstart | Fehlermeldung und Deaktivierung von Aktienkäufen und -verkäufen |

Grundsätzlich wird zwischen fehlenden Daten und tatsächlichen Nullwerten unterschieden. Können Werte aufgrund fehlender Ausgangsdaten nicht berechnet werden, wird anstelle eines Nullwerts ein entsprechender Hinweis angezeigt. Dadurch werden Fehlinterpretationen vermieden und der Benutzer erhält eine verständliche Rückmeldung über den aktuellen Zustand der Anwendung.

### 12.3 Technische Fehler

Bei technischen Fehlern innerhalb der Anwendung muss sichergestellt werden, dass keine unvollständigen oder widersprüchlichen Daten gespeichert werden.

Zusammengehörige Datenbankänderungen werden deshalb innerhalb einer gemeinsamen Datenbanktransaktion durchgeführt. Dabei gilt das Prinzip der Atomarität: Entweder werden alle zusammengehörigen Änderungen erfolgreich gespeichert oder keine davon.

Dieses Prinzip wird insbesondere beim Aktienkauf /-verkauf, der Registrierung eines neuen Benutzers angewendet.

Tritt während eines solchen Vorgangs ein Fehler auf, werden sämtliche noch nicht abgeschlossenen Änderungen rückgängig gemacht. Dieser Vorgang wird als Rollback bezeichnet. Der Benutzer erhält eine entsprechende Fehlermeldung und kann den Vorgang erneut versuchen. Der zuvor gespeicherte Zustand bleibt erhalten.

**Schaubild: Ablauf einer Datenbanktransaktion am Beispiel eines Aktienkaufs**

```mermaid
flowchart TD
    A["Aktienkauf"] --> B["Guthaben reduzieren"]
    B --> C["Aktienbestand erhöhen"]
    C --> D["Transaktion dokumentieren"]
    D --> E{"Alle Änderungen erfolgreich?"}
    E -->|Ja| F["Alle Änderungen speichern"]
    E -->|Nein| G["Alle Änderungen rückgängig machen"]

    classDef backend fill:#16a34a,color:#fff,stroke:#15803d
    classDef decision fill:#d97706,color:#fff,stroke:#b45309
    classDef error fill:#dc2626,color:#fff,stroke:#b91c1c

    class A,B,C,D,F backend
    class E decision
    class G error
```

**Legende:**

- Grün: Verarbeitungsschritte im Backend und erfolgreiche Speicherung
- Orange: Überprüfung der erfolgreichen Durchführung
- Rot: Rückgängigmachen der Änderungen (Rollback)
- Pfeile: Reihenfolge der Verarbeitungsschritte

### 12.4 Allgemeine Fehlermeldungen

Fehlermeldungen innerhalb von DividendLife werden einheitlich, verständlich und in deutscher Sprache formuliert.

Dabei gelten folgende Anforderungen:

- Der Benutzer erhält eine verständliche Information über die Ursache des Fehlers.
- Wenn möglich, wird dem Benutzer erklärt, wie der Fehler behoben werden kann.
- Fehlermeldungen zu ungültigen Benutzereingaben werden direkt beim betroffenen Eingabefeld angezeigt.
- Technische Fehler werden dem Benutzer in vereinfachter Form mitgeteilt.
- Detaillierte technische Fehlerinformationen werden intern im Backend protokolliert.

Die interne Protokollierung von Fehlern wird als Logging bezeichnet. Sie dient dazu, technische Probleme nachzuvollziehen und deren Ursachen zu identifizieren.

Sensible Informationen wie Passwörter werden nicht in den Protokollen gespeichert.

## 13.  Datenschutz und Datensicherheit

DividendLife berücksichtigt grundlegende Anforderungen an den Schutz personenbezogener Daten und die Sicherheit der Benutzerkonten.

Dabei gelten folgende Anforderungen:

- Passwörter werden niemals im Klartext gespeichert, sondern ausschließlich als sichere Passwort-Hashwerte.
- Der Zugriff auf geschützte Bereiche der Anwendung ist nur angemeldeten Benutzern möglich.
- Jeder Benutzer kann ausschließlich auf seine eigenen personenbezogenen Daten, sein virtuelles Guthaben, sein Portfolio, seine Transaktionen und seine Einstellungen zugreifen.
- Bei jeder geschützten Anfrage wird die Zugriffsberechtigung im Backend überprüft.

Dadurch wird verhindert, dass unberechtigte Personen auf persönliche Daten oder den Spielstand anderer Benutzer zugreifen können.
