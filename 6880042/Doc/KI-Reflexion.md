# KI-Reflexion – DividendLife

<!-- date: 2026-11-27 -->

> **Status: Entwurf.** Dieses Dokument enthält zwei Arten von Inhalten:
> **Belegte Fakten** aus dem Projekt (mit Verweis auf KI-Log, Code oder
> Testdokument) und **Platzhalter `[AUTORIN: …]`**, die nur Lilly Dürr ausfüllen kann,
> weil es um persönliche Erfahrungen, Entscheidungen und Einschätzungen geht. Die KI
> erfindet diese nicht. Vor der Abgabe müssen alle Platzhalter ersetzt werden.

## 1. Einsatz der KI im Projekt

Eingesetzt wurde ein KI-Codeassistent in der Implementierung, im Testen und in der
Dokumentation. Jeder größere Schritt steht im KI-Log (KI-001 bis KI-063).

| Phase | Unterstützung (laut KI-Log) |
|---|---|
| Frontend 5.1–5.6 | KI-050 bis KI-055 |
| Handel, Portfolio, Dividenden, Transaktionen, Einstellungen | KI-056 bis KI-060 |
| Externe Daten, Dividenden, Chart.js | KI-061 |
| Zentraler Programmstart | KI-062 |
| Abgabeprüfung (Stil, Mermaid im Code, Dokumentenabgleich) | KI-063 |
| Dokumentation, Mermaid, Tests | durchgängig |

`[AUTORIN: Welche Phasen davor (Analyse, Spezifikation, Backend) mit KI entstanden
sind und in welchem Umfang – aus Deiner Erinnerung ergänzen.]`

## 2. Was die KI geleistet hat (belegt)

* Umsetzung von Seiten, Logik und Tests nach vorhandener Spezifikation.
* Auswertung der echten TraderFox-Seiten und Übernahme von 40 IDs, Tickern und
  Detail-URLs (KI-061).
* Erstellung der einmaligen Prüfskripte und von 128 ausgeführten Prüfungen
  (`6-test_und_inbetriebnahme.md`).

## 3. Fehler, Schwächen und Korrekturen (belegt im Projekt)

| Nr. | Was passierte | Wie es erkannt wurde | Lehre |
|---|---|---|---|
| 1 | Bestehender Backend-Code übergab beim Kauf den Ticker statt der Aktien-ID. Jeder Kauf endete mit `STOCK_NOT_FOUND`. | Erst durch einen Test mit simuliertem Kurs sichtbar; mit den Testdaten ohne gültigen Kurs war der Kauf bisher nie bis zu dieser Stelle gelangt. | Ein Pfad, der nie ausgeführt wurde, kann einen Fehler verbergen. Ein „funktioniert“ aus früheren Tests sagt nichts über ungetestete Pfade. |
| 2 | In `setPortfolioMetric` löste ein übergebenes `undefined` den Default-Wert aus; der Portfoliowert hätte eine Farbklasse bekommen. | Review des eigenen Codes vor dem Test. | Standardwerte in JavaScript und Python verhalten sich bei `undefined` bzw. `None` unterschiedlich zur Erwartung. |
| 3 | Die ersten Entwürfe der Mermaid-Diagramme (ER-Diagramm, Klassendiagramm) beschrieben Attribute und Methoden teils aus der Erinnerung der KI und waren falsch (z. B. `user_id` in `transactions`, `withdraw()` statt `debit_balance()`). | Automatischer Abgleich mit `Base.metadata` und `def`-Listen. | KI-Diagramme sind plausibel formuliert, aber nicht automatisch korrekt. |
| 4 | Eine Aussage zum Börsenplatz („Echtzeit Euro“) wurde zunächst ohne Beleg im Testdokument formuliert. | Nachträgliche Prüfung der Quelle; Aussage entfernt und durch das tatsächlich Belegte ersetzt. | Eine KI formuliert Vermutungen im Ton von Fakten. |
| 5 | Beim zentralen Programmstart wurde SIGINT in einer Hintergrund-Shell ignoriert; der Prozess blieb stehen. | Praktischer Test des Beendens. | Plattform- und Umgebungsverhalten lässt sich nicht aus dem Code allein ableiten. |
| 6 | TraderFox liefert die erwartete Dividende (Betrag, Rhythmus) nicht, nur eine Rendite. Die Spezifikation setzt das voraus. | Analyse der echten Seite. | Die Annahme der Spezifikation war nicht an der Datenquelle geprüft. |
| 7 | Beim Eintragen der Ergänzungen in Anforderungsanalyse und Aufgabenstellung nannte die KI zunächst falsche Abschnittsnummern (5.3 statt 5.1, 8 statt 11.3). | Gegenprüfung mit den Überschriften der Dokumente. | Verweise zwischen Dokumenten müssen gegen den Originaltext geprüft werden. |

`[AUTORIN: Weitere Fehler aus der früheren Zusammenarbeit (KI-001 bis KI-055), die
Du erlebt hast – im Log nachlesen und mit eigenen Worten ergänzen.]`

## 4. Kritische Bewertung: Schwachstellen einer Vollumsetzung durch KI

Aus diesem Projekt ableitbar (belegt):

1. **Ungeprüfte Annahmen über externe Quellen.** Die KI hatte zunächst keine
   Sicht auf TraderFox. Erst die Analyse zeigte, dass Betrag und Rhythmus fehlen. Die
   Lösung (Näherung) ist eine Schätzung mit bekannter Ungenauigkeit.
2. **Tests prüfen nur, was simuliert wird.** Die Handelstests nutzen einen
   gemockten Kursabruf. Ein erfolgreicher Kauf mit echtem Live-Kurs wurde nicht
   getestet, weil nach Handelsschluss keine aktuellen Kurse verfügbar sind. Die
   Aussage „128 Prüfungen bestanden“ bedeutet also nicht „fehlerfrei im Betrieb“.
3. **Testumgebung ≠ Zielumgebung.** Alle Skripte liefen unter Linux. Windows und
   ein echter Browser wurden nicht geprüft (Tests M01–M12 offen).
4. **Rechtliche und fachliche Fragen** (Nutzungsbedingungen, Anlagehinweise) kann die
   KI nicht verbindlich beantworten; das Projekt kennzeichnet sie als eigene Prüfung.
5. **Abweichungen zwischen Dokumenten.** Spezifikation, Anforderungen und Code gingen
   auseinander (z. B. `localhost`, Dividende je Aktie). Ohne ausdrücklichen Abgleich
   bleiben sie unbemerkt.
6. **Umfang vor Verständnis.** Viel Code entsteht schnell; das Verständnis der
   Autorin muss Schritt halten.

`[AUTORIN: Welche dieser Punkte hast Du selbst bemerkt, welche nicht? Welche weiteren
Grenzen hast Du erlebt?]`

## 5. Eigene Entscheidungen

Belegt (Rückfragen vom 2026-11-27): Die Autorin entschied sich für die
Dividendennäherung über die Rendite, für TraderFox als einzige Quelle, für eine
separate Testdokumentation und Testumgebung.

`[AUTORIN: Weitere Entscheidungen – Architektur, Gestaltung, Verworfenes, und warum.]`

## 6. Eigene Überprüfung

Die Ergebnisse der KI-Läufe sind in `6-test_und_inbetriebnahme.md` mit Status
getrennt in „ausgeführt (Linux)“ und „offen (Windows/Browser)“.

`[AUTORIN: Was hast Du selbst geprüft, nachvollzogen, geändert? Welche
Testergebnisse unter Windows hast Du bestätigt?]`

## 7. Erworbene Kenntnisse

`[AUTORIN: Was hast Du technisch gelernt (z. B. FastAPI, SQLAlchemy, JWT, Scheduler,
Testen mit Mocks)? Nur wahrheitsgemäß.]`

## 8. Vorteile, Nachteile, Risiken

`[AUTORIN: Deine Einschätzung. Hinweis zur Struktur – Vorteile: Geschwindigkeit,
Konsistenz der Docstrings; Risiken: siehe Abschnitt 3 und 4.]`

## 9. Kritische Bewertung der entstandenen Anwendung

Belegt: siehe `6-test_und_inbetriebnahme.md`, Kapitel 8 (Dividendennäherung) und
Kapitel 9 (offene Punkte).

`[AUTORIN: Gesamteinschätzung: Was ist gelungen, was nicht, was würdest Du anders
machen?]`
