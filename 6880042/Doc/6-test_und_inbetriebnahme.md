# 6 – Test und Inbetriebnahme

<!-- date: 2026-11-27, zuletzt aktualisiert: 2026-11-30 -->

## 1. Zweck und Einordnung

Dieses Dokument beschreibt die Teststrategie, Testumgebung, Testdaten und die
Ergebnisse der Prüfungen ab Frontend-Kapitel 5.7. Die Aufgabenstellung verlangt
**beschriebene** Tests mit Test-ID, Testfall, Vorbereitung, Eingabe und erwartetem
Ergebnis (mindestens zwei je Funktion). Diese stehen in den Docstrings unter
„Test:“. Die hier dokumentierten, einmalig ausgeführten Skripte sind eine
**zusätzliche** Funktionskontrolle und ersetzen die Beschreibungen nicht.

Die bisherige Nummerierung (Tests 1 bis 235) steht in den Kapiteln 1 bis 5.6. Die
hier verwendeten IDs (T, F, J, E, X, M) sind neue Gruppen und setzen die alte
Nummerierung nicht fort; sie werden unten den Kapiteln zugeordnet.

**Wichtig:** Alle Ergebnisse der Gruppen T, D, F, J, E und X wurden am 2026-11-27 und
(nach den Ergänzungen) am 2026-11-30 in einer Linux-Entwicklungsumgebung (Python 3.14.4, Node 22, jsdom) ausgeführt. Die
Ausführung unter Windows mit PowerShell und die manuellen Tests M01–M12 stehen noch
**aus** und müssen von der Autorin bestätigt werden.

## 2. Teststrategie

```mermaid
flowchart LR
    D[Docstring-Testbeschreibungen<br/>2 je Funktion] --> A[einmalige Skripte<br/>tests_manual/]
    A --> T[T: Backend-Verträge]
    A --> X[X: externe Daten]
    A --> F[F: Frontend-Seiten]
    A --> J[J: JS-Hilfsfunktionen]
    A --> E[E: Browserverhalten jsdom]
    A --> M[M: manuelle Tests<br/>echter Browser]
```

| Ebene | Werkzeug | Was wird geprüft |
|---|---|---|
| Backend-API | FastAPI-TestClient, temporäre SQLite-DB, gemockter Kursabruf | Handel, Fehlercodes, Mandantentrennung, Beträge |
| Externe Daten | simulierte TraderFox-Seiten (`unittest.mock`) | Rendite-Parsing, Plausibilität, Fehlerverhalten |
| Frontend-Seiten | TestClient | Routen, Vorlagen, Whitelist |
| JS-Funktionen | Node | Cent-Umrechnung |
| Browserverhalten | jsdom gegen laufende Server | echte JS-Dateien, Dialoge, Eingaben |
| Manuell | echter Browser | Optik, Fokus, Responsive, Konsole |

## 3. Testumgebung und Sicherheit

* **Produktive Datenbank wird nicht verändert.** `tests_manual/trade_env.py`
  setzt vor dem Import `CONFIG["database_path"]` auf eine temporäre Datei. Nach
  den Skriptläufen wurde per `cmp` bestätigt, dass `Backend/data/dividendlife.db`
  durch die Prüfskripte nicht verändert wird. Ein Start der Anwendung selbst
  (`python main.py`) verändert die Datenbank dagegen im normalen Betrieb.
* **Die produktive Kursprüfung bleibt aktiv.** Nur die Methode, die den
  TraderFox-Kurs abruft (`StockService._fetch_stock_price`), wird ersetzt. Aktualität
  (`max_price_age`), Kursvergleich (`PRICE_CHANGED`) und Guthabenprüfung laufen
  unverändert im echten Code.
* Testaktien (`TSTA`, `TSTB`) und Testbenutzer existieren nur in der temporären
  Datenbank. Die ausgelieferte Datenbank enthält keine Testaktien mehr (siehe
  Kapitel 9, Punkt 12).
* **Hinweis zur Aussagekraft:** Die Prüfung des *echten* externen Abrufs ist damit
  nicht abgedeckt (siehe 7: Live-Prüfung und Einschränkungen).

### Ausführung

```powershell
# im Ordner Project, aktivierte virtuelle Umgebung
python tests_manual/run_trade_tests.py
python tests_manual/run_frontend_tests.py
python tests_manual/run_external_tests.py
node tests_manual/js_unit_test.js

# Browsertest (einmalig: im Ordner tests_manual/e2e "npm install jsdom")
python tests_manual/e2e/e2e_server.py --no-refresh   # Terminal 1
node tests_manual/e2e/e2e_browser.js       # Terminal 2
```

`e2e_server.py` verwendet `/tmp/set_price` als Signaldatei; unter Windows muss der
Pfad in beiden Skripten angepasst werden (bisher nur unter Linux ausgeführt).

## 4. Testergebnisse

Stand 2026-11-30, Entwicklungsumgebung Linux, letzter Gesamtlauf am 2026-11-30. Gesamt: **163 Prüfungen, alle bestanden** (T und D 35, F 9, J 10, X 16, E 93).

### 4.1 Backend-Verträge des Aktienhandels und Dashboard (T und D, 35 Prüfungen)

Skript: `run_trade_tests.py`. D01 bis D07 prüfen die ergänzten Dashboard-Kennzahlen (Aufgabenstellung 5.2). Beispiel Finanzrechnung aus der Projektübergabe:
5 Aktien zu 100 €, danach 3 Aktien zu 130 € verkauft.

| ID | Prüfung | Ergebnis |
|---|---|---|
| T01 | Kaufinfo: Kurs noch nicht aktuell -> max 0 | bestanden |
| T02 | Kauf 5 x 100 EUR -> 201, Gesamt 500.00 | bestanden |
| T03 | Guthaben nach Kauf 12500.00, max 125 | bestanden |
| T04 | PRICE_CHANGED -> 409 mit Details | bestanden |
| T05 | Nach PRICE_CHANGED keine Teilbuchung (Bestand 5) | bestanden |
| T06 | Zu wenig Guthaben -> INSUFFICIENT_BALANCE | bestanden |
| T07 | Ungueltige Anzahl 0 -> 400/422 | bestanden |
| T07 | Ungueltige Anzahl -1 -> 400/422 | bestanden |
| T07 | Ungueltige Anzahl 1.5 -> 400/422 | bestanden |
| T07 | Ungueltige Anzahl '3' -> 400/422 | bestanden |
| T08 | Fremde user_id im Request wird abgelehnt | bestanden |
| T09 | Kursabruf schlaegt fehl -> 503 STOCK_DATA_UNAVAILABLE | bestanden |
| T10 | Unbekannte Aktie -> 404 STOCK_NOT_FOUND | bestanden |
| T11 | Verkaufsinfo: max 5, Position vollstaendig | bestanden |
| T12 | Fremde Position (Info) -> 404 | bestanden |
| T13 | Fremde Position (Verkauf) -> 404 POSITION_NOT_FOUND | bestanden |
| T14 | Verkauf mit altem Kurs -> PRICE_CHANGED 130.00 / 390.00 | bestanden |
| T15 | Teilverkauf 3 x 130: Erloes 390, Gewinn 90 (30 %) | bestanden |
| T16 | Rest: 2 Aktien, Einkaufswert 200, Wert 260 | bestanden |
| T17 | Verkauf ueber Bestand -> INSUFFICIENT_QUANTITY | bestanden |
| T18 | Vollverkauf 2 x 130 -> 201 | bestanden |
| T19 | Verkaufte Position nicht mehr im Portfolio | bestanden |
| T20 | Guthaben: 13000-500+390+260 = 13150.00 | bestanden |
| T21 | Historie: 3 Eintraege, neueste zuerst, Kauf ohne Gewinn | bestanden |
| T22 | Zweiter Benutzer sieht keine fremden Transaktionen | bestanden |
| T23 | Ohne Token -> 401 | bestanden |
| T24 | Zweiter Benutzer: 40 x 320 = 12800 -> 201 | bestanden |
| T25 | Danach Rest 200 EUR -> INSUFFICIENT_BALANCE | bestanden |
| D01 | Leeres Konto: investiert 0, realisiert 0 | bestanden |
| D02 | Nach Kauf 5 x 100: investiertes Kapital 500.00 | bestanden |
| D03 | Verkauf 3 x 130: realisiert 90.00, investiert 200.00 | bestanden |
| D04 | Gewinn 90 und Verlust 30: Summe 60.00 | bestanden |
| D05 | Fremder Benutzer sieht 0.00 / 0.00 | bestanden |
| D06 | Unbekannte Dividende: monatlich None (nicht 0) | bestanden |
| D07 | Dividende 6 EUR x 2 Aktien x 0,7 / 12 = 0.7000 | bestanden |

Prüfung des Rechenbeispiels (T02, T15, T16, T18, T20): Kaufbetrag 500 €,
Verkaufserlös 390 €, realisierter Gewinn 90 € (30 %), Rest 2 Aktien mit
Einkaufswert 200 € und Wert 260 €, Endguthaben 13.000 − 500 + 390 + 260 = 13.150 €.

### 4.2 Frontend-Seiten (F, 9 Prüfungen)

Skript: `run_frontend_tests.py`.

| ID | Prüfung | Ergebnis |
|---|---|---|
| F01 | /stocks/1/buy -> 200 | bestanden |
| F02 | /stocks/1/buy enthaelt Handelsformular | bestanden |
| F01 | /portfolio/1/sell -> 200 | bestanden |
| F02 | /portfolio/1/sell enthaelt Handelsformular | bestanden |
| F03 | /stocks/0/buy -> 422 | bestanden |
| F03 | /stocks/-1/buy -> 422 | bestanden |
| F03 | /portfolio/abc/sell -> 422 | bestanden |
| F04 | Datenroute ohne Token -> 401 | bestanden |
| F05 | Ungueltige ID in Datenroute -> 404 | bestanden |

### 4.3 JavaScript-Hilfsfunktionen (J, 10 Prüfungen)

Skript: `js_unit_test.js`.

| ID | Prüfung | Ergebnis |
|---|---|---|
| J01 | 180.00 | bestanden |
| J02 | 45.5 | bestanden |
| J03 | drei Nachkommastellen | bestanden |
| J04 | abc | bestanden |
| J05 | null | bestanden |
| J06 | negativ | bestanden |
| J07 | 5 Cent | bestanden |
| J08 | 180.00 | bestanden |
| J09 | Grenzwert exakt | bestanden |
| J10 | null ergibt Gedankenstrich | bestanden |

### 4.4 Externe Datenbeschaffung und Scheduler (X, 16 Prüfungen)

Skript: `run_external_tests.py` mit simulierten TraderFox-Seiten.

| ID | Prüfung | Ergebnis |
|---|---|---|
| X01 | Rendite 1,62% -> 1.62 | bestanden |
| X02 | Neuestes Jahr '-' -> naechstaelteres Jahr | bestanden |
| X03 | Nur '-' -> None (unbekannt, nicht 0) | bestanden |
| X04 | Seite ohne Tabelle -> ValueError | bestanden |
| X05 | 2 % bei 100 EUR -> 2.00 EUR Dividende | bestanden |
| X06 | Dividendenzeitpunkt gesetzt | bestanden |
| X07 | Rhythmus bleibt unbekannt (None) | bestanden |
| X08 | Unplausible Rendite 28,53 % nicht gespeichert | bestanden |
| X09 | Keine neue Rendite: alter Wert bleibt erhalten | bestanden |
| X10 | Netzwerkfehler: alter Wert bleibt, kein Absturz | bestanden |
| X11 | Abrufe deaktiviert: StockService wird nicht aufgerufen | bestanden |
| X12 | Aktie ohne Stammdaten: kein Abruf, kein Fehler im Log | bestanden |
| X13 | Samstag ist keine Handelszeit | bestanden |
| X14 | Ohne force außerhalb der Handelszeit: kein Abruf | bestanden |
| X15 | Mit force außerhalb der Handelszeit: ein Abruf | bestanden |
| X16 | Start außerhalb der Handelszeit: Erstladen erst nach dem Nachholen | bestanden |

### 4.5 Browserverhalten (E, 93 Prüfungen)

Skript: `e2e_browser.js` (jsdom führt die echten JS-Dateien gegen die laufenden
Server aus). Der Demo-Server wird für diesen Test mit `--no-refresh` gestartet (siehe Kapitel 9, Punkt 13).
Besonders aussagekräftig:

* **E16 bis E22:** Bei `PRICE_CHANGED` bleibt der Dialog offen, der neue Kurs
  (110,00 €) und Betrag (330,00 €) werden angezeigt, es wurde **nichts** gekauft
  (Bestand bleibt 5), ein Abbruch ändert nichts.
* **E23 bis E25:** Erst nach erneuter Bestätigung wird gekauft. Dreifacher
  Mehrfachklick erzeugt **genau eine** Transaktion (Bestand 5 + 3 = 8, zwei
  getrennte Kaufpositionen).
* **E46:** Eine unbekannte Dividende erscheint als Gedankenstrich, nicht als 0 €.
* **E65:** Nach der Kontolöschung ist der Token ungültig.

| ID | Prüfung | Ergebnis |
|---|---|---|
| E00 | Registrierung | bestanden |
| E01 | Kaufseite zeigt Inhalt | bestanden |
| E02 | Unternehmensname | bestanden |
| E03 | Button gesperrt ohne Eingabe | bestanden |
| E04 | Kurs aktuell: keine Warnung | bestanden |
| E05 | Handel bei aktuellem Kurs freigegeben | bestanden |
| E06 | Vorbereitungskauf 5 x 100 | bestanden |
| E07 | (Seite neu geladen) | bestanden |
| E08 | Maximal kaufbar 125 (12500/100) | bestanden |
| E09 | Ungueltige Anzahl 0 gesperrt | bestanden |
| E09 | Ungueltige Anzahl -1 gesperrt | bestanden |
| E09 | Ungueltige Anzahl 1,5 gesperrt | bestanden |
| E09 | Ungueltige Anzahl abc gesperrt | bestanden |
| E09 | Ungueltige Anzahl 1.5 gesperrt | bestanden |
| E10 | Zu gross gesperrt | bestanden |
| E11 | Gueltige Anzahl aktiviert Button | bestanden |
| E12 | Vorschau 300,00 | bestanden |
| E13 | Maximum uebernehmen | bestanden |
| E14 | Bestaetigungsdialog offen | bestanden |
| E15 | Dialog zeigt Gesamtbetrag | bestanden |
| E16 | Nach PRICE_CHANGED Dialog weiter offen (keine Auto-Transaktion) | bestanden |
| E17 | Hinweis neuer Kurs 110,00 | bestanden |
| E18 | Neuer Gesamtbetrag 330,00 | bestanden |
| E19 | Kursanzeige aktualisiert | bestanden |
| E20 | Mehrfachklick + Kursaenderung: nichts gekauft (Bestand 5) | bestanden |
| E21 | Abbruch schliesst Dialog | bestanden |
| E22 | Abbruch: Bestand unveraendert | bestanden |
| E23 | Nach Bestaetigung: Kauf erfolgreich | bestanden |
| E24 | Mehrfachklick erzeugt genau EINEN Kauf (5+3=8) | bestanden |
| E25 | Getrennte Kaufpositionen | bestanden |
| E26 | Portfoliowert angezeigt | bestanden |
| E27 | Eine Unternehmenszeile | bestanden |
| E28 | Aufklappen zeigt 2 Kaufpositionen | bestanden |
| E29 | Verkaufslinks je Position | bestanden |
| E30 | Suche ohne Treffer | bestanden |
| E31 | Suche behaelt Aufklappzustand | bestanden |
| E32 | Filter Verlust | bestanden |
| E33 | Verkaufsseite zeigt Inhalt | bestanden |
| E34 | Maximal verkaufbar 5 (aelteste Position) | bestanden |
| E35 | Urspruengliche Anzahl | bestanden |
| E36 | Erloesvorschau 220,00 | bestanden |
| E37 | Teilverkauf erfolgreich | bestanden |
| E38 | Realisierter Gewinn 20,00 / 10,00 % | bestanden |
| E39 | Unbekannte Position: Hinweis | bestanden |
| E40 | 3 Transaktionen | bestanden |
| E41 | Neueste zuerst | bestanden |
| E42 | Filter Kaeufe | bestanden |
| E43 | Ungueltiger Zeitraum erkannt | bestanden |
| E44 | Zeitraum ohne Treffer | bestanden |
| E45 | Dividendenzeile | bestanden |
| E46 | Unbekannte Dividende als Strich, nicht 0 | bestanden |
| E47 | Warnung unvollstaendige Dividenden | bestanden |
| E48 | Benutzername angezeigt | bestanden |
| E49 | Name vorausgefuellt | bestanden |
| E50 | Ungueltiger Name abgelehnt | bestanden |
| E51 | Name gespeichert | bestanden |
| E52 | Ausgabe hinzugefuegt | bestanden |
| E53 | Summe 1.200,50 | bestanden |
| E54 | Doppelte Bezeichnung abgelehnt | bestanden |
| E55 | Ungueltiger Betrag abgelehnt (keine Anfrage) | bestanden |
| E56 | Bearbeiten vorausgefuellt | bestanden |
| E57 | Ausgabe bearbeitet, Summe aktualisiert | bestanden |
| E58 | Loeschen abgebrochen: Ausgabe bleibt | bestanden |
| E59 | Ausgabe geloescht, Leerzustand | bestanden |
| E60 | Schwaches Passwort abgelehnt | bestanden |
| E61 | Falsches aktuelles Passwort angezeigt | bestanden |
| E62 | Passwort geaendert, Felder geleert | bestanden |
| E63 | Falsches Passwort: Konto bleibt | bestanden |
| E64 | Konto existiert noch | bestanden |
| E65 | Konto geloescht, Token ungueltig | bestanden |
| E70 | Dashboard zeigt: Guthaben | bestanden |
| E70 | Dashboard zeigt: Investiertes Kapital | bestanden |
| E70 | Dashboard zeigt: Depotwert | bestanden |
| E70 | Dashboard zeigt: Unrealisierter G/V | bestanden |
| E70 | Dashboard zeigt: Realisierter G/V | bestanden |
| E70 | Dashboard zeigt: Erwartete Dividende | bestanden |
| E70 | Dashboard zeigt: Deckungsgrad | bestanden |
| E71 | Investiertes Kapital ist eine Zahl | bestanden |
| E72 | Unbekannte Dividende als Strich, nicht 0 | bestanden |
| E80 | Leeres Portfolio: Button zur Aktienuebersicht (B1) | bestanden |
| E81 | Dashboard ohne Ausgaben: Button zu den Einstellungen (B2) | bestanden |
| E82 | Hinweis fordert zum Hinterlegen auf (B3) | bestanden |
| E83 | Mit Ausgaben: kein Button | bestanden |
| E84 | Abmeldung: Laufanzeige sichtbar (B5) | bestanden |
| E90 | Ohne Kursaenderung: kein Hinweis | bestanden |
| E91 | Kursaenderung: Hinweis mit neuem Kurs | bestanden |
| E92 | Angezeigter Kurs aendert sich NICHT von selbst | bestanden |
| E93 | Eingabe und Gesamtbetrag bleiben unveraendert | bestanden |
| E94 | Klick uebernimmt den neuen Kurs | bestanden |
| E95 | Gesamtbetrag nach Uebernahme neu berechnet, Anzahl bleibt | bestanden |
| E96 | Offener Dialog: keine Kursabfrage, kein Hinweis | bestanden |
| E97 | Nach Abbruch: Hinweis beim naechsten Intervall | bestanden |
| E98 | Nach pagehide keine weiteren Kursabfragen | bestanden |

Die Konsole meldete einen einzigen jsdom-Hinweis („Not implemented: navigation to
another Document“). Er entsteht, weil jsdom die Weiterleitung nach der
Kontolöschung nicht ausführen kann, und ist kein Programmfehler.

## 5. Manuelle Tests (M) – Status: ausstehend

Diese Tests setzen einen echten Browser voraus und wurden **nicht** ausgeführt.

| ID | Testfall | Vorbereitung | Eingabe | Erwartetes Ergebnis | Ergebnis |
|---|---|---|---|---|---|
| M01 | Optik Kaufseite | App starten, anmelden | Unter `/stocks` bei einer beliebigen Aktie auf „Kaufen“ klicken | Gestaltung wie übrige Seiten (grüne Töne), Dialog zentriert | offen |
| M02 | Tastatur Kauf | Kaufseite | Tab, Eingabe, Enter, Esc | Dialog per Tastatur bedienbar, Esc schließt, Fokus sichtbar | offen |
| M03 | Responsive | Fenster auf 400 px | Kauf-, Portfolio-, Einstellungsseite | Tabellen scrollen horizontal, nichts abgeschnitten | offen |
| M04 | Portfolio aufklappen | zwei Käufe derselben Aktie | Namen anklicken, 20 s warten | Positionen bleiben nach der Aktualisierung aufgeklappt | offen |
| M05 | Diagramme ohne CDN | Netzwerk blockieren (CDN nicht nötig) | Dashboard, Aktienübersicht | Diagramme erscheinen, im Network-Reiter keine externe Anfrage | offen |
| M06 | Zurück nach Logout | angemeldet | Abmelden, „Zurück“ | Anmeldeseite, keine fremden Daten sichtbar | offen |
| M07 | Zurück nach Kontolöschung | Testkonto | Konto löschen, „Zurück“ | Anmeldeseite, keine Daten | offen |
| M08 | Konsole | alle Seiten | Konsole beobachten | keine JavaScript-Fehler | offen |
| M09 | Network-Reiter | Portfolio 60 s offen | Reiter beobachten | je 20 s eine Anfrage, keine überlappenden | offen |
| M10 | Zentraler Start unter Windows | PowerShell | `python main.py`, dann Strg+C | beide Server beendet, keine Prozesse im Task-Manager | offen |
| M11 | Belegter Port unter Windows | Port 8000 belegen | `python main.py` | verständliche Meldung, nichts gestartet | offen |
| M12 | Persistenz | Käufe durchgeführt | App beenden, neu starten | Spielstand vollständig vorhanden | offen |

## 6. Integrationsablauf (Abschnitt 11.1 der Projektübergabe)

Der 32-Schritte-Ablauf wurde **nicht als Ganzes** am echten System ausgeführt.
Teile sind durch die Skripte abgedeckt:

| Schritte | Abdeckung |
|---|---|
| 2, 3 Registrierung, Startguthaben | E00, T03, T20 (13.000 €) |
| 8–13 Kauf, getrennte Positionen | T02, T24, E24, E25 |
| 14 Dividenden | E45–E47 |
| 15–18 Ausgaben | E52–E59 |
| 19–23 Teil- und Vollverkauf, Historie | T15–T21, E37, E38, E40–E42 |
| 24–27 Name, Passwort | E50, E51, E60–E62 |
| 29–30 Neustart, Persistenz | **nicht abgedeckt** (M12) |
| 31–32 Löschung | E63–E65; Löschen *aller* Benutzerdaten nicht direkt geprüft |

### Mehrbenutzerfähigkeit (11.2)

Abgedeckt: getrennte Transaktionen (T22), Zugriff auf fremde Position (T12, T13),
getrenntes Guthaben (T24, T25). **Nicht abgedeckt:** getrennte Ausgaben und
Dividenden zweier Benutzer, Löschung eines Benutzers ohne Einfluss auf andere.

## 7. Externe Datenquelle: Live-Prüfung und Einschränkungen

Am 2026-11-27 wurde TraderFox einmalig abgerufen (nur zur Analyse, mit
Pausen von 0,6 s zwischen Detailseiten):

* **DAX-Übersicht:** 40 Aktien mit eindeutiger ID, Name und Detailseite;
  40 Ticker, keine doppelten, alle Währung EUR. Sie wurden in `config.json`
  übernommen (`stock_metadata`).
* **Kursimport live:** `update_stock_data()` speicherte 40 von 40 Aktien erfolgreich.
* **Einzelkursprüfung live:** Die Prüfung eines Einzelkurses vor einem Handel wurde
  zum Zeitpunkt der Messung (21:15 UTC, nach Handelsschluss 17:30 Uhr Berliner Zeit)
  **korrekt abgelehnt**, da der Kurszeitpunkt älter als `max_price_age` (60 s) war.
  Der Zeitstempel `t` bezeichnet den Zeitpunkt des Kurses (letzte Notierung
  21:59:58 Berliner Zeit), nicht den Abrufzeitpunkt. Ein **erfolgreicher** Live-Kauf
  wurde daher **nicht** getestet und muss während der Börsenzeiten geprüft werden.
* **Währung und Börsenplatz:** TraderFox führt auf Detailseiten mehrere Börsenplätze
  mit teils stark abweichenden Kursen (bei der ersten Analyse zeigte „Bats EU“
  244,975 € statt etwa 173,5 €). Die Anwendung liest den Kurs `v` aus den
  eingebetteten Stammdaten und prüft Währung `EUR` und Ticker. **Nicht belegt** ist,
  welchem Börsenplatz `v` entspricht; die Werte lagen bei der Stichprobe nahe an den
  deutschen Börsenplätzen (ADS: `v` = 173,275 €, Tabelle 173,4 bis 173,8 €). Ein
  Ausreißerschutz (Vergleich mit dem Vortagskurs) wurde **nicht** implementiert.
* **Handelszeit:** Die Quelle notierte noch um 21:59:58 Uhr (Berliner Zeit), der
  Scheduler ruft Kurse jedoch nur bis 17:30 Uhr ab. Das ist eine Abweichung zwischen
  Anforderung und Quelle, kein Fehler; sie wird hier nur festgehalten.
* **Vorheriger Schlusskurs** ist eine Näherung: `previous_close` wird aus Kurs und
  prozentualer Veränderung berechnet, nicht als eigener Wert gelesen.
* **Nutzungsbedingungen (keine Rechtsberatung):** Die AGB (traderfox.de/hauptseite/
  unternehmen/agbs.html, Stand November 2021) wurden am 2026-11-27 vollständig
  gelesen, nicht juristisch bewertet.
  * Sinngemäß enthalten sie: Informationen "ausschließlich zur privaten Nutzung
    bestimmt"; "Weitergabe an Dritte ohne ausdrückliche Zustimmung des Herausgebers
    untersagt"; alle Angaben ohne Gewähr; keine Anlageberatung; weitgehender
    Haftungsausschluss.
  * Nicht enthalten: Regeln zu automatisierten Abrufen, Crawlern, Datenbanken oder
    Schnittstellen. Die AGB beschreiben im Kern Abonnements (Trading-Desk); ob sie
    für öffentlich abrufbare Seiten gelten, ist ungeklärt. `robots.txt` lieferte
    keine Regeln (HTML-Seite), ein Impressum unter der geprüften Adresse nicht.
  * **Offen:** Ob die Bereitstellung der Kurse in der Anwendung für Dritte (z. B.
    Prüfer) eine "Weitergabe" ist, ist nicht geklärt.
  * **Entscheidung der Autorin (2026-11-27):** Die Nutzung für das lokale,
    nicht kommerzielle Studienprojekt wird als akzeptabel eingestuft. Eine
    ausdrückliche Erlaubnis von TraderFox oder eine Bestätigung durch die
    Hochschule liegt **nicht** vor und wird hier nicht behauptet.
* `external_data_updates_enabled` steht in der ausgelieferten `config.json` auf `true`
  (Entscheidung der Autorin am 2026-11-27; die AGB-Prüfung liegt bei der Autorin).
* **Live-Test des Backends (2026-11-27, 23:10 Uhr Berliner Zeit, leere Datenbank):**
  Beim Start wurden 40 Aktien mit Kurs, 38 mit Dividende und 0 mit Rhythmus angelegt
  (Continental verworfen, Zalando ohne Rendite). Ein Kauf nachts wurde korrekt mit
  `STOCK_DATA_UNAVAILABLE` abgelehnt. **Ein erfolgreicher Live-Kauf bleibt offen** und
  ist nur Mo–Fr 09:00–17:30 Uhr prüfbar.

## 8. Dividendennäherung (bewusste Abweichung)

**Befund:** TraderFox liefert je Geschäftsjahr nur eine Dividendenrendite in
Prozent (Tabelle `table-pd`). Es gibt **keinen** Eurobetrag je Aktie und **keinen**
Ausschüttungsrhythmus.

**Entscheidung der Autorin (Rückfrage am 2026-11-27):** Variante „Rendite als
Näherung“.

**Umsetzung:** `StockService.update_dividend_data()` setzt
`annual_dividend = aktueller Kurs × neueste bekannte Rendite / 100`. Ein „-“ wird
übersprungen und das nächstältere Jahr genommen. Renditen über 15 %
(`MAX_PLAUSIBLE_YIELD`) gelten als Datenfehler und werden nicht gespeichert; der
Rhythmus bleibt `NULL` (unbekannt).

**Auswirkungen und Schwächen:**

1. Die Rendite bezieht sich auf einen *historischen* Kurs. Multipliziert mit dem
   aktuellen Kurs entsteht eine Schätzung, die vom tatsächlich ausgeschütteten
   Betrag abweicht. Sie ist **keine** Ankündigung.
2. Für 2 von 40 Aktien entstand live keine Dividende: Continental (28,53 %,
   verworfen) und Zalando (keine Rendite vorhanden). Sie bleiben unbekannt, nicht 0 €.
3. Der Abruf liefert keinen Zeitpunkt der Hauptversammlung oder Auszahlung.
4. `dividend_data_current` gilt nur am selben Kalendertag; ohne neue Abfrage
   erscheint die Dividende am Folgetag als „nicht aktuell“.

**Dokumentation:** Die Abweichung wurde am 2026-11-27 in der Anforderungsanalyse
(Abschnitt 5.1 und 11.1) und in der technischen Spezifikation (Abschnitt 3.2,
Datenmodell der Aktie) als Ergänzung eingetragen. Der Originaltext blieb erhalten.

## 9. Soll-Ist-Abweichungen und offene Punkte

| Nr. | Punkt | Stand |
|---|---|---|
| 1 | `refresh_trade_price` rief `refresh_stock_price` mit dem **Ticker** statt der Aktien-ID auf. Im Test lieferte dadurch jeder Kauf `STOCK_NOT_FOUND`. | **behoben** (`Backend/api/portfolio.py`), durch T02 bestätigt |
| 2 | Die technische Spezifikation nannte `localhost`; verwendet wird `127.0.0.1`. | **angepasst** (Spezifikation 5.1 und 6.1) |
| 3 | Die Ursache der beobachteten Verzögerung (~2 s) wurde **nicht** nachgewiesen. Die Umstellung auf `127.0.0.1` vermeidet eine mögliche IPv6-Auflösung, ist aber ungemessen. | offen, in Windows messen |
| 4 | `requirements.txt` enthielt `starlette` und `httpx` nicht. | ergänzt, in frischer Umgebung getestet |
| 5 | Diagrammfarben wiederholen sich nach acht Aktien; keine Begrenzung gleichzeitiger Historienanfragen. | unverändert offen |
| 6 | Kaufbuttons der Aktienübersicht bleiben bei nicht aktuellen Kursen aktiv. Die Kaufseite sperrt den Handel stattdessen eindeutig. | bewusste Entscheidung, bestätigen |
| 7 | Börsenfeiertage werden vom Scheduler nicht berücksichtigt. | offen |
| 8 | `_is_trading_time` schließt 17:30 Uhr ein; Kurse werden also bis einschließlich 17:30 abgerufen. | zu bestätigen |
| 9 | Anforderungen an Windows (`python main.py`, Pfade der Testskripte). | ausstehend (M10, M11) |
| 10 | KI-Log: KI-056 war im Log bisher nicht vorhanden; die Nummern 056 bis 062 wurden fortlaufend neu vergeben. | siehe KI-Log |
| 11 | Die Aufgabenstellung (Abschnitt 4 und 5.3) schloss die Speicherung historischer Kurse aus; umgesetzt ist sie laut Anforderungsanalyse 11.3. | **Ergänzung** in der Aufgabenstellung eingetragen |
| 12 | Die Entwicklungsdatenbank enthielt 40 echte DAX-Aktien (Stand 30.11.2026) und Entwicklungs-Benutzer mit Klarnamen und Geburtsdaten. Sie ist seit dem 30.11.2026 durch die `.gitignore` aus dem Repository ausgeschlossen (`Backend/data/*.db`), die zwei `.bak`-Sicherungen wurden gelöscht; ein frischer Klon legt die Datenbank beim Start selbst an und lädt die 40 Aktien (geprüft). Die fiktiven Testaktien TSTA bis TSTE und ihre 640 Testkurse wurden am 2026-11-30 entfernt, weil sie nie aktuell werden konnten und in der Aktienübersicht dauerhaft die Meldung "Einige Aktienkurse sind nicht aktuell" auslösten. Vorher wurde eine Sicherung angelegt (`dividendlife_vor_testdaten_loeschung_20261130_143305.bak`); Fremdschlüssel- und Integritätsprüfung danach ohne Befund. | **bereinigt** (Entscheidung der Autorin), in der README dokumentiert |
| 13 | **SQLite-Sperre im Backend (Befund, unbehoben):** Mit `autocommit=False` (Python 3.14, `sqlite3`) bricht ein Schreibzugriff **ohne Wartezeit** mit `database is locked` ab, wenn dieselbe Transaktion vorher gelesen hat und gleichzeitig ein anderer Schreiber aktiv ist. Das `busy_timeout` von 5 s greift dann nicht. Im Standardmodus von SQLAlchemy wartet derselbe Ablauf 2 s und gelingt. Nachgestellt mit dem Scheduler-Pfad und parallelen Registrierungen. Mögliche Folge im Betrieb: Während einer Kursaktualisierung (alle 20 s) kann ein Schreibzugriff mit HTTP 500 scheitern. Nicht geprüft: Häufigkeit im echten Betrieb und Verhalten unter Windows. | **offen**, Autorin prüft zuerst unter Windows |
| 14 | Anforderungsanalyse 4.4 ("Dashboard aktualisiert sich, sobald sich relevante Werte ändern"). Umgesetzt: Das Dashboard lädt beim Öffnen sofort (`initializeDashboard`) und danach alle 20 Sekunden. Nach einem Kauf zeigt es den neuen Stand also **sofort**, sobald man die Seite öffnet. Nur wenn das Dashboard in einem **anderen Browser-Tab** offen bleibt, während man woanders kauft, zeigt dieser Tab den neuen Stand erst beim nächsten Abruf (bis zu 20 s später). Eine Aktualisierung beim Zurückwechseln zum Tab (`visibilitychange`) wurde nicht umgesetzt. Das Verhalten "sofort beim Öffnen" ist nicht durch einen eigenen Test belegt. | **Randfall offen**, bewusst nicht umgesetzt (B6) |
| 15 | B4 (keine Aktieninformationen: rote Fehlermeldung, keine Kaufen-Buttons) wurde einmalig mit einer leeren Datenbank in jsdom geprüft (Meldung sichtbar, Klasse `message-error`, 0 Aktienzeilen), ist aber **nicht** Teil des wiederholbaren Browsertests. | Nachweis nur in diesem Dokument |
| 16 | Die Kurshistorie der ausgelieferten Datenbank besteht aus genau einem Kurspunkt je Aktie (30.11.2026, 09:00 Uhr), weil die früheren Testkurse mit den Testaktien entfernt wurden und für die echten Aktien keine ältere Historie existiert. Das Diagramm in der Aktienübersicht zeigt deshalb vorerst einen einzelnen Punkt; eine Linie entsteht erst nach weiteren Handelstagen (09:00 und 17:30 Uhr). Ein Hinweis bei nur einem Kurspunkt wurde am 30.11.2026 umgesetzt und auf Wunsch der Autorin wieder entfernt. Es werden bewusst **keine** Kurse rückwirkend erzeugt. | **offen**, Historie wächst mit der Zeit |

## 10. Inbetriebnahme

Aus einer frischen virtuellen Umgebung (Linux) wurde `requirements.txt` installiert
und alle Importe der Anwendung erfolgreich geprüft. Der zentrale Start
(`python main.py`) wurde unter Linux real getestet:

| Prüfung | Ergebnis |
|---|---|
| Start, `/health` des Backends, Frontend `/login` | bestanden |
| Statische Datei Chart.js unter `/static/vendor/chartjs/` | bestanden (HTTP 200) |
| Zweiter Start bei belegtem Port | Meldung, Exit-Code 1, fremder Prozess unberührt |
| Beenden per SIGINT | beide Server nicht mehr erreichbar, keine Prozesse übrig |

Die Windows-Prüfung steht aus (M10, M11).
