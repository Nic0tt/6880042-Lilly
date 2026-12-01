
/*
    Modulbeschreibung:
    Abruf und Darstellung der Transaktionshistorie mit
    Suche, Filtern und Sortierung. Die Daten werden beim
    Öffnen der Seite geladen und nicht zyklisch abgefragt.

    author: Lilly Dürr
    date: 2026-11-27
    version: 1.0.0
    licence: All rights reserved

    KI-Unterstützung: KI-059
*/

"use strict";


let transactionData = null;

let transactionRequestCounter = 0;

const dayFormatter = new Intl.DateTimeFormat(
    "en-CA",
    {timeZone: "Europe/Berlin"}
);


/**
 * Ermittelt den Berliner Kalendertag eines Zeitpunkts.
 *
 * Test:
 * - 2026-03-10T23:30:00Z ergibt 2026-03-11 (Europe/Berlin).
 * - Ein ungültiger Zeitpunkt ergibt null.
 */
function getBerlinDay(value) {

    const date = new Date(value);

    return Number.isFinite(date.getTime())
        ? dayFormatter.format(date)
        : null;

}


/**
 * Prüft Start- und Enddatum.
 *
 * Test:
 * - Zwei gültige Daten in richtiger Reihenfolge ergeben null.
 * - Ein Startdatum nach dem Enddatum ergibt eine Fehlermeldung.
 * - Ein einzelnes Datum ist zulässig.
 */
function validateDateRange(from, to) {

    if (from && to && from > to) {

        return "Das Startdatum darf nicht nach dem Enddatum liegen.";

    }

    return null;

}


/**
 * Ermittelt die sichtbaren Transaktionen.
 *
 * Test:
 * - Die Suche findet Unternehmen und Kürzel.
 * - Der Typfilter zeigt nur Käufe oder Verkäufe.
 * - Der Zeitraum schließt Start- und Endtag ein.
 * - Die Sortierung kehrt die Reihenfolge um.
 */
function getVisibleTransactions(from, to) {

    const query = document
        .getElementById("tx-search")
        .value.trim().toLowerCase();

    const type = document.getElementById("tx-type").value;

    const direction = document.getElementById("tx-sort").value;

    const entries = transactionData.filter(entry => {

        const day = getBerlinDay(entry.transaction_date);

        return (
            (
                entry.company_name.toLowerCase().includes(query) ||
                entry.ticker.toLowerCase().includes(query)
            ) &&
            (type === "ALL" || entry.transaction_type === type) &&
            (!from || (day !== null && day >= from)) &&
            (!to || (day !== null && day <= to))
        );

    });

    entries.sort((a, b) => {

        const result = (
            Date.parse(a.transaction_date) -
            Date.parse(b.transaction_date)
        ) || (a.transaction_id - b.transaction_id);

        return direction === "asc" ? result : -result;

    });

    return entries;

}


/**
 * Erstellt die Zeile einer Transaktion.
 *
 * Test:
 * - Ein Verkauf zeigt Gewinn oder Verlust farbig.
 * - Ein Kauf zeigt Gedankenstriche statt realisierter Werte.
 * - Der Kaufpreis wird deutsch formatiert.
 */
function createTransactionRow(entry) {

    const sell = entry.transaction_type === "SELL";

    const profitClass = sell
        ? getValueClass(entry.realized_profit_loss)
        : null;

    const row = el("tr");

    row.append(
        cell(formatDateTime(entry.transaction_date)),
        cell(entry.company_name),
        cell(entry.ticker),
        cell(sell ? "Verkauf" : "Kauf"),
        cell(String(entry.quantity), {numeric: true}),
        cell(formatCurrency(entry.transaction_price), {numeric: true}),
        cell(formatCurrency(entry.total_amount), {numeric: true}),
        cell(
            sell
                ? formatCurrency(entry.realized_profit_loss, true)
                : "–",
            {numeric: true, valueClass: profitClass}
        ),
        cell(
            sell
                ? formatPercentage(
                    entry.realized_profit_loss_percentage,
                    true
                )
                : "–",
            {numeric: true, valueClass: profitClass}
        )
    );

    return row;

}


/**
 * Stellt die Tabelle dar.
 *
 * Test:
 * - Eine leere Historie zeigt einen eigenen Hinweis.
 * - Keine Treffer zeigen einen anderen Hinweis.
 * - Ein ungültiger Zeitraum zeigt eine Fehlermeldung.
 */
function renderTransactions() {

    if (transactionData === null) {

        return;

    }

    const from = document.getElementById("tx-from").value;

    const to = document.getElementById("tx-to").value;

    const error = document.getElementById("tx-date-error");

    const message = validateDateRange(from, to);

    error.textContent = message || "";

    error.hidden = message === null;

    const entries = message === null
        ? getVisibleTransactions(from, to)
        : [];

    document
        .getElementById("tx-body")
        .replaceChildren(...entries.map(createTransactionRow));

    const empty = document.getElementById("tx-empty");

    empty.hidden = entries.length > 0;

    empty.textContent = message !== null
        ? "Bitte korrigiere den Zeitraum."
        : transactionData.length === 0
            ? "Du hast noch keine Transaktionen durchgeführt."
            : "Keine passenden Transaktionen gefunden.";

    document.getElementById("tx-count").textContent =
        `${entries.length} von ${transactionData.length} Transaktionen`;

}


/**
 * Lädt die Transaktionen.
 *
 * Test:
 * - Eine erfolgreiche Antwort wird dargestellt.
 * - Ein Fehler zeigt eine Meldung und keine Tabelle.
 * - Veraltete Antworten werden verworfen.
 */
async function loadTransactions() {

    const counter = ++transactionRequestCounter;

    const status = document.getElementById("tx-status");

    try {

        const data = await apiRequest("/portfolio/transactions");

        if (counter !== transactionRequestCounter) {

            return;

        }

        status.hidden = true;

        transactionData = data;

        renderTransactions();

    } catch (error) {

        if (
            counter !== transactionRequestCounter ||
            error.status === 401
        ) {

            return;

        }

        status.textContent = error.message;

        status.hidden = false;

        document.getElementById("tx-empty").textContent =
            "Die Transaktionen konnten nicht geladen werden.";

    }

}


document.addEventListener("DOMContentLoaded", () => {

    for (const id of [
        "tx-search", "tx-type", "tx-from", "tx-to", "tx-sort"
    ]) {

        document
            .getElementById(id)
            .addEventListener(
                id === "tx-search" ? "input" : "change",
                renderTransactions
            );

    }

    loadTransactions();

});


window.addEventListener("pageshow", event => {

    if (event.persisted) {

        loadTransactions();

    }

});


// End of module
