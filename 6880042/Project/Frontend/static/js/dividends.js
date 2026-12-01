
/*
    Modulbeschreibung:
    Abruf und Darstellung der Dividendenübersicht mit
    Zeitraumwahl und automatischer Aktualisierung alle
    20 Sekunden. Die Berechnung erfolgt im Backend.

    author: Lilly Dürr
    date: 2026-11-27
    version: 1.0.0
    licence: All rights reserved

    KI-Unterstützung: KI-058
*/

"use strict";


const DIVIDEND_INTERVAL = 20000;

const FREQUENCY_LABELS = {
    ANNUAL: "Jährlich",
    SEMI_ANNUAL: "Halbjährlich",
    QUARTERLY: "Vierteljährlich",
    MONTHLY: "Monatlich"
};

let dividendRequestCounter = 0;

let dividendLoaded = false;


/**
 * Übersetzt einen Ausschüttungsrhythmus in eine Anzeige.
 *
 * Test:
 * - QUARTERLY ergibt Vierteljährlich.
 * - null und leere Werte ergeben einen Gedankenstrich.
 * - Ein unbekannter Text wird unverändert angezeigt.
 */
function formatFrequency(value) {

    if (typeof value !== "string" || !value.trim()) {

        return "–";

    }

    return FREQUENCY_LABELS[value] || value;

}


/**
 * Erstellt eine Tabellenzeile eines Unternehmens.
 *
 * Test:
 * - Unbekannte Dividenden werden als Gedankenstrich dargestellt.
 * - Eine bekannte Dividende von 0 wird als 0,00 Euro dargestellt.
 * - Der Anteil erzeugt einen Balken mit passender Breite.
 */
function createDividendRow(entry) {

    const share = toNumber(entry.contribution_percentage);

    const shareCell = document.createElement("td");

    shareCell.classList.add("numeric");

    shareCell.textContent = formatPercentage(share);

    if (share !== null) {

        shareCell.appendChild(
            el(
                "div",
                {
                    className: "share-bar",
                    attrs: {"aria-hidden": "true"}
                },
                el("span", {
                    attrs: {
                        style: `width: ${Math.min(100, Math.max(0, share))}%`
                    }
                })
            )
        );

    }

    const row = el("tr");

    row.append(
        cell(entry.company_name),
        cell(entry.ticker),
        cell(String(entry.quantity), {numeric: true}),
        cell(formatCurrency(entry.annual_dividend_per_share), {numeric: true}),
        cell(formatFrequency(entry.dividend_frequency)),
        cell(formatCurrency(entry.net_dividend), {numeric: true}),
        shareCell,
        cell(formatDateTime(entry.dividend_updated))
    );

    return row;

}


/**
 * Stellt die Dividendenübersicht dar.
 *
 * Test:
 * - Ein leeres Portfolio zeigt einen Hinweis.
 * - Veraltete oder fehlende Dividenden zeigen eine Warnung.
 * - Alle Kennzahlen werden formatiert dargestellt.
 */
function renderDividends(data) {

    const set = (id, value) => {

        document.getElementById(id).textContent = formatCurrency(value);

    };

    set("dv-gross", data.annual_gross_dividends);

    set("dv-net", data.annual_net_dividends);

    set("dv-monthly", data.monthly_net_dividends);

    set("dv-quarterly", data.quarterly_net_dividends);

    const selected = {
        MONTHLY: data.monthly_net_dividends,
        QUARTERLY: data.quarterly_net_dividends,
        YEARLY: data.annual_net_dividends
    }[data.period];

    set("dv-selected", selected);

    const rows = data.contributions.map(createDividendRow);

    document.getElementById("dv-body").replaceChildren(...rows);

    const empty = document.getElementById("dv-empty");

    empty.hidden = rows.length > 0;

    empty.textContent = "Dein Portfolio ist leer. " +
        "Es gibt keine erwarteten Dividenden.";

    const status = document.getElementById("dv-status");

    const unknown = data.contributions.some(
        entry => entry.annual_dividend_per_share === null
    );

    if (rows.length > 0 && (!data.dividend_data_current || unknown)) {

        status.textContent = unknown
            ? "Für einige Aktien liegen keine Dividendeninformationen " +
              "vor. Die Summen sind unvollständig."
            : "Die Dividendeninformationen sind nicht aktuell.";

        status.hidden = false;

    } else {

        status.hidden = true;

    }

    document.getElementById("dv-updated").textContent =
        "Zuletzt abgerufen: " + formatDateTime(new Date().toISOString());

    dividendLoaded = true;

}


/**
 * Ruft die Dividenden für den gewählten Zeitraum ab.
 *
 * Test:
 * - Eine Antwort für den gewählten Zeitraum wird dargestellt.
 * - Eine Antwort eines früheren Zeitraums wird verworfen.
 * - Ein Fehler behält vorhandene Daten mit Warnhinweis.
 */
async function refreshDividends(isActive) {

    const counter = ++dividendRequestCounter;

    const period = document.getElementById("dv-period").value;

    try {

        const data = await apiRequest(
            `/portfolio/dividends?period=${encodeURIComponent(period)}`
        );

        if (
            !isActive() ||
            counter !== dividendRequestCounter
        ) {

            return;

        }

        renderDividends(data);

    } catch (error) {

        if (!isActive() || error.status === 401) {

            return;

        }

        const status = document.getElementById("dv-status");

        status.textContent = dividendLoaded
            ? "Aktualisierung fehlgeschlagen. " +
              "Angezeigte Daten können veraltet sein."
            : error.message;

        status.hidden = false;

        if (!dividendLoaded) {

            document.getElementById("dv-empty").textContent =
                "Die Dividenden konnten nicht geladen werden.";

        }

    }

}


const dividendPoller = createPoller(
    refreshDividends,
    DIVIDEND_INTERVAL
);

bindPollerToPage(dividendPoller);

document.addEventListener("DOMContentLoaded", () => {

    document
        .getElementById("dv-period")
        .addEventListener("change", () => dividendPoller.trigger());

});


// End of module
