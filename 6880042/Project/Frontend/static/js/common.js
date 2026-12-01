
/*
    Modulbeschreibung:
    Gemeinsame Hilfsfunktionen der Seiten Portfolio,
    Dividenden, Transaktionen und Einstellungen:
    periodische Aktualisierung ohne überlappende Anfragen
    und das Erzeugen von DOM-Elementen ohne innerHTML.

    author: Lilly Dürr
    date: 2026-11-27
    version: 1.0.0
    licence: All rights reserved

    KI-Unterstützung: KI-057
*/

"use strict";


/**
 * Erstellt einen Aktualisierungsdienst.
 *
 * Die Aufgabe wird sofort und danach jeweils nach Ablauf des
 * Intervalls ausgeführt. Läuft noch eine Aufgabe, wird keine
 * zweite gestartet. Nach stop() werden Antworten verworfen.
 *
 * Test:
 * - start() führt die Aufgabe sofort einmal aus.
 * - Ein zweites start() erzeugt keinen zweiten Timer.
 * - Nach stop() wird keine weitere Aufgabe geplant.
 * - trigger() startet bei laufender Aufgabe keine zweite.
 */
function createPoller(task, interval) {

    let timer = null;

    let running = false;

    let active = false;

    /**
     * Führt die Aufgabe aus und plant die nächste Ausführung.
     *
     * Test:
     * - Eine laufende oder beendete Aufgabe startet nicht erneut.
     * - Nach Abschluss wird die nächste Ausführung geplant.
     */
    async function run() {

        if (!active || running) {

            return;

        }

        running = true;

        try {

            await task(() => active);

        } catch (error) {

            // Fehler behandelt die Aufgabe selbst.

        } finally {

            running = false;

            if (active) {

                clearTimeout(timer);

                timer = setTimeout(run, interval);

            }

        }

    }

    return {

        /**
         * Startet den Dienst und führt die Aufgabe sofort aus.
         *
         * Test:
         * - Mit Sitzung wird die Aufgabe einmal ausgeführt.
         * - Ohne Sitzung oder bei laufendem Dienst passiert nichts.
         */
        start() {

            if (active || !getSessionToken()) {

                return;

            }

            active = true;

            run();

        },

        /**
         * Beendet den Dienst und verwirft den Timer.
         *
         * Test:
         * - Nach stop() wird keine Aufgabe mehr geplant.
         * - Ein mehrfacher Aufruf verursacht keinen Fehler.
         */
        stop() {

            active = false;

            clearTimeout(timer);

            timer = null;

        },

        /**
         * Löst eine sofortige Aktualisierung aus.
         *
         * Test:
         * - Bei aktivem, untätigem Dienst startet sofort ein Lauf.
         * - Bei laufender Aufgabe wird kein zweiter Lauf gestartet.
         */
        trigger() {

            if (active && !running) {

                clearTimeout(timer);

                run();

            }

        }

    };

}


/**
 * Verbindet einen Aktualisierungsdienst mit dem Seitenlebenszyklus.
 *
 * Test:
 * - Beim Laden der Seite startet der Dienst.
 * - pagehide beendet den Dienst.
 * - Eine aus dem Cache wiederhergestellte Seite startet ihn erneut.
 */
function bindPollerToPage(poller) {

    document.addEventListener("DOMContentLoaded", () => poller.start());

    window.addEventListener("pagehide", () => poller.stop());

    window.addEventListener(
        "pageshow",
        event => {

            if (event.persisted) {

                poller.start();

            }

        }
    );

}


/**
 * Erzeugt ein DOM-Element mit Text und Kindern.
 *
 * Test:
 * - Klasse und Text werden gesetzt.
 * - Kinder werden angehängt, null-Kinder übersprungen.
 * - HTML-Zeichen im Text werden nicht interpretiert.
 */
function el(tag, options = {}, ...children) {

    const element = document.createElement(tag);

    if (options.className) {

        element.className = options.className;

    }

    if (options.text !== undefined) {

        element.textContent = options.text;

    }

    for (const [name, value] of Object.entries(options.attrs || {})) {

        element.setAttribute(name, value);

    }

    for (const child of children) {

        if (child) {

            element.appendChild(child);

        }

    }

    return element;

}


/**
 * Erzeugt eine Tabellenzelle mit Text und optionaler Wertfarbe.
 *
 * Test:
 * - Der Text wird gesetzt.
 * - Eine Wertklasse färbt positive/negative Werte.
 * - numeric richtet rechts aus.
 */
function cell(text, {numeric = false, valueClass = null} = {}) {

    const td = document.createElement("td");

    td.textContent = text;

    if (numeric) {

        td.classList.add("numeric");

    }

    if (valueClass) {

        td.classList.add(valueClass);

    }

    return td;

}


/**
 * Vergleicht zwei Zahlen und sortiert unbekannte Werte ans Ende.
 *
 * Test:
 * - 1 und 2 aufsteigend ergibt einen negativen Wert.
 * - Absteigend kehrt die Reihenfolge um.
 * - null steht in beiden Richtungen hinten.
 */
function compareNullable(a, b, direction) {

    if (a === null && b === null) {

        return 0;

    }

    if (a === null) {

        return 1;

    }

    if (b === null) {

        return -1;

    }

    return direction === "asc" ? a - b : b - a;

}


// End of module
