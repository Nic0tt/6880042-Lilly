
/*
    Modulbeschreibung:
    Abruf und Darstellung der Portfolioübersicht mit Suche,
    Sortierung, Filter, aufklappbaren Kaufpositionen und
    automatischer Aktualisierung alle 20 Sekunden.

    author: Lilly Dürr
    date: 2026-11-27
    version: 1.0.0
    licence: All rights reserved

    KI-Unterstützung: KI-057
*/

"use strict";


const PORTFOLIO_INTERVAL = 20000;

let portfolioData = null;

const expandedStocks = new Set();


/**
 * Liefert den numerischen Sortierwert einer Aktie.
 *
 * Test:
 * - Unbekannte Werte ergeben null.
 * - Der Wert wird je Sortierfeld aus dem Bestand gelesen.
 */
function getPortfolioSortValue(entry, field) {

    if (field === "value") {

        return toNumber(entry.current_value);

    }

    if (field === "profit") {

        return toNumber(entry.unrealized_profit_loss);

    }

    return toNumber(entry.stock.dividend_yield);

}


/**
 * Ermittelt die sichtbaren Bestände nach Suche, Filter und Sortierung.
 *
 * Test:
 * - Die Suche findet Unternehmen und Kürzel ohne Groß-/Kleinschreibung.
 * - Der Filter Verlust zeigt nur negative bekannte Werte.
 * - Unbekannte Gewinne erscheinen weder bei Gewinn noch bei Verlust.
 * - Absteigende Sortierung setzt unbekannte Werte ans Ende.
 */
function getVisiblePortfolio() {

    const query = document
        .getElementById("pf-search")
        .value.trim().toLowerCase();

    const filter = document.getElementById("pf-filter").value;

    const [field, direction] = document
        .getElementById("pf-sort")
        .value.split(":");

    const entries = portfolioData.stocks.filter(entry => {

        const matches = (
            entry.stock.company_name.toLowerCase().includes(query) ||
            entry.stock.ticker.toLowerCase().includes(query)
        );

        const profit = toNumber(entry.unrealized_profit_loss);

        if (filter === "profit" && !(profit !== null && profit > 0)) {

            return false;

        }

        if (filter === "loss" && !(profit !== null && profit < 0)) {

            return false;

        }

        return matches;

    });

    entries.sort((a, b) => {

        if (field === "name") {

            const result = a.stock.company_name.localeCompare(
                b.stock.company_name,
                "de"
            );

            return direction === "asc" ? result : -result;

        }

        return compareNullable(
            getPortfolioSortValue(a, field),
            getPortfolioSortValue(b, field),
            direction
        );

    });

    return entries;

}


/**
 * Erstellt die Detailzeile mit den Kaufpositionen.
 *
 * Test:
 * - Jede Kaufposition erzeugt eine Zeile mit Verkaufslink.
 * - Der Verkaufslink verweist auf /portfolio/{id}/sell.
 * - Fehlende Werte werden als Gedankenstrich dargestellt.
 */
function createPositionDetails(entry) {

    const head = el("tr", {}, ...[
        "Kaufdatum", "Gekauft", "Verbleibend", "Kaufpreis",
        "Gesamtkaufpreis", "Einkaufswert", "Aktueller Wert",
        "Gewinn/Verlust €", "Gewinn/Verlust %", "Aktion"
    ].map(label => el("th", {text: label, attrs: {scope: "col"}})));

    const rows = entry.positions.map(position => {

        const profitClass = getValueClass(
            position.unrealized_profit_loss
        );

        const sellLink = el("a", {
            className: "button button-secondary",
            text: "Verkaufen",
            attrs: {
                href: `/portfolio/${position.position_id}/sell`,
                "aria-label": (
                    `${entry.stock.company_name}, Position vom ` +
                    `${formatDateTime(position.purchase_date)} verkaufen`
                )
            }
        });

        const action = document.createElement("td");

        action.appendChild(sellLink);

        const row = el("tr");

        row.append(
            cell(formatDateTime(position.purchase_date)),
            cell(String(position.original_quantity), {numeric: true}),
            cell(String(position.remaining_quantity), {numeric: true}),
            cell(formatCurrency(position.purchase_price), {numeric: true}),
            cell(formatCurrency(position.original_cost), {numeric: true}),
            cell(formatCurrency(position.remaining_cost), {numeric: true}),
            cell(formatCurrency(position.current_value), {numeric: true}),
            cell(
                formatCurrency(position.unrealized_profit_loss, true),
                {numeric: true, valueClass: profitClass}
            ),
            cell(
                formatPercentage(
                    position.unrealized_profit_loss_percentage,
                    true
                ),
                {numeric: true, valueClass: profitClass}
            ),
            action
        );

        return row;

    });

    const table = el(
        "table",
        {className: "data-table position-table"},
        el("thead", {}, head),
        el("tbody", {}, ...rows)
    );

    const detailCell = el(
        "td",
        {attrs: {colspan: "8"}},
        el("div", {className: "table-container"}, table)
    );

    return el(
        "tr",
        {className: "position-details"},
        detailCell
    );

}


/**
 * Erstellt die Hauptzeile eines Unternehmens.
 *
 * Test:
 * - Der Name ist ein Button mit aria-expanded.
 * - Ein Klick klappt die Positionen auf und wieder zu.
 * - Nicht aktuelle Kurse erhalten einen Hinweis.
 */
function createStockSummaryRow(entry) {

    const stockId = entry.stock.stock_id;

    const expanded = expandedStocks.has(stockId);

    const toggle = el("button", {
        className: "link-button",
        text: `${expanded ? "▼" : "▶"} ${entry.stock.company_name}`,
        attrs: {
            type: "button",
            "aria-expanded": expanded ? "true" : "false"
        }
    });

    toggle.addEventListener("click", () => {

        if (expandedStocks.has(stockId)) {

            expandedStocks.delete(stockId);

        } else {

            expandedStocks.add(stockId);

        }

        renderPortfolio();

        document
            .querySelector(`[data-toggle-id="${stockId}"]`)
            ?.focus();

    });

    toggle.dataset.toggleId = String(stockId);

    const nameCell = document.createElement("td");

    nameCell.appendChild(toggle);

    const priceCell = cell(
        formatCurrency(entry.stock.current_price),
        {numeric: true}
    );

    if (!entry.stock.stock_data_current) {

        priceCell.appendChild(
            el("span", {
                className: "stock-data-warning",
                text: "Nicht aktuell"
            })
        );

    }

    const profitClass = getValueClass(entry.unrealized_profit_loss);

    const row = el("tr", {className: "stock-summary"});

    row.append(
        nameCell,
        cell(entry.stock.ticker),
        cell(String(entry.total_quantity), {numeric: true}),
        priceCell,
        cell(formatCurrency(entry.remaining_cost), {numeric: true}),
        cell(formatCurrency(entry.current_value), {numeric: true}),
        cell(
            formatCurrency(entry.unrealized_profit_loss, true),
            {numeric: true, valueClass: profitClass}
        ),
        cell(
            formatPercentage(entry.unrealized_profit_loss_percentage, true),
            {numeric: true, valueClass: profitClass}
        )
    );

    return row;

}


/**
 * Setzt Text und Farbe einer Kennzahl.
 *
 * Test:
 * - Ein positiver Wert wird grün dargestellt.
 * - Ein fehlender Wert zeigt einen Gedankenstrich ohne Farbe.
 */
function setPortfolioMetric(id, text, colored, value = null) {

    const element = document.getElementById(id);

    element.textContent = text;

    element.classList.remove("positive", "negative", "neutral");

    if (colored) {

        element.classList.add(getValueClass(value));

    }

}


/**
 * Stellt Kennzahlen und Tabelle dar.
 *
 * Test:
 * - Ein leeres Portfolio zeigt einen Hinweis und einen Button
 *   zur Aktienübersicht statt einer Tabelle.
 * - Eine erfolglose Suche zeigt einen eigenen Hinweis.
 * - Aufgeklappte Unternehmen bleiben beim Neuzeichnen aufgeklappt.
 */
function renderPortfolio() {

    if (portfolioData === null) {

        return;

    }

    setPortfolioMetric(
        "pf-value",
        formatCurrency(portfolioData.portfolio_value),
        false
    );

    setPortfolioMetric(
        "pf-profit",
        formatCurrency(portfolioData.unrealized_profit_loss, true),
        true,
        portfolioData.unrealized_profit_loss
    );

    setPortfolioMetric(
        "pf-profit-pct",
        formatPercentage(
            portfolioData.unrealized_profit_loss_percentage,
            true
        ),
        true,
        portfolioData.unrealized_profit_loss_percentage
    );

    const body = document.getElementById("pf-body");

    const entries = getVisiblePortfolio();

    const rows = [];

    for (const entry of entries) {

        rows.push(createStockSummaryRow(entry));

        if (expandedStocks.has(entry.stock.stock_id)) {

            rows.push(createPositionDetails(entry));

        }

    }

    body.replaceChildren(...rows);

    const empty = document.getElementById("pf-empty");

    empty.hidden = entries.length > 0;

    empty.textContent = portfolioData.stocks.length === 0
        ? "Dein Portfolio ist leer. Kaufe Aktien in der Aktienübersicht."
        : "Keine passenden Aktien gefunden.";

    document.getElementById("pf-empty-action").hidden = !(
        portfolioData.stocks.length === 0
    );

}


/**
 * Zeigt einen Hinweis zum Datenabruf.
 *
 * Test:
 * - Ein Text macht den Hinweis sichtbar.
 * - null blendet ihn aus.
 */
function setPortfolioStatus(text) {

    const element = document.getElementById("pf-status");

    element.textContent = text || "";

    element.hidden = !text;

}


/**
 * Ruft das Portfolio ab und stellt es dar.
 *
 * Test:
 * - Eine erfolgreiche Antwort wird dargestellt.
 * - Ein Fehler behält die letzten Daten mit Warnhinweis.
 * - Nach pagehide wird keine Antwort mehr dargestellt.
 */
async function refreshPortfolio(isActive) {

    try {

        const data = await apiRequest("/portfolio");

        if (!isActive()) {

            return;

        }

        portfolioData = data;

        setPortfolioStatus(null);

        document.getElementById("pf-updated").textContent =
            "Zuletzt aktualisiert: " + formatDateTime(
                new Date().toISOString()
            );

        renderPortfolio();

    } catch (error) {

        if (!isActive() || error.status === 401) {

            return;

        }

        setPortfolioStatus(
            portfolioData === null
                ? error.message
                : "Aktualisierung fehlgeschlagen. " +
                  "Angezeigte Daten können veraltet sein."
        );

        if (portfolioData === null) {

            document.getElementById("pf-empty").textContent =
                "Das Portfolio konnte nicht geladen werden.";

        }

    }

}


const portfolioPoller = createPoller(
    refreshPortfolio,
    PORTFOLIO_INTERVAL
);

bindPollerToPage(portfolioPoller);

document.addEventListener("DOMContentLoaded", () => {

    for (const id of ["pf-search", "pf-sort", "pf-filter"]) {

        document
            .getElementById(id)
            .addEventListener(
                id === "pf-search" ? "input" : "change",
                renderPortfolio
            );

    }

});


// End of module
