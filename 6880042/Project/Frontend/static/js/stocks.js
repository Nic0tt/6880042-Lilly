
/*
    Modulbeschreibung:
    Darstellung, Suche und Sortierung von Aktien
    sowie Vergleich historischer Aktienkurse.

    author: Lilly Dürr
    date: 2026-11-17
    version: 1.0.0
    licence: All rights reserved

    KI-Unterstützung: KI-055
*/

"use strict";


const STOCK_INTERVAL = 20000;

const STOCK_HISTORY_INTERVAL = 60000;

const STOCK_CHART_COLORS = [
    "#287a56",
    "#4679b5",
    "#b7791f",
    "#8b5fbf",
    "#c44e52",
    "#258b91",
    "#765744",
    "#d16c32"
];

let availableStocks = [];

const selectedStocks = new Set();

const stockColors = new Map();

let stocksActive = false;

let stocksRunning = false;

let stockHistoryRunning = false;

let stockHistoryVersion = 0;

let stockTimer = null;

let stockHistoryTimer = null;

let performanceChart = null;

let priceChart = null;


/**
 * Zeigt eine Meldung in einem HTML-Element an.
 *
 * Test:
 * - Eine Meldung wird sichtbar dargestellt.
 * - Ein leerer Text blendet die Meldung aus.
 */
function setStockMessage(id, message, type = "warning") {

    const element = document.getElementById(id);

    element.textContent = message;

    element.hidden = !message;

    if (id === "stocks-status") {

        element.className = `message message-${type}`;

    }

}


/**
 * Filtert und sortiert die vorhandenen Aktien.
 *
 * Test:
 * - Die Suche nach ADS findet adidas.
 * - Die Suche ignoriert Gross- und Kleinschreibung.
 * - Numerische Werte werden numerisch sortiert.
 * - Fehlende Werte stehen am Ende der Tabelle.
 */
function getVisibleStocks() {

    const search = document.getElementById(
        "stock-search"
    ).value.trim().toLocaleLowerCase("de-DE");

    const [field, direction] = document.getElementById(
        "stock-sort"
    ).value.split(":");

    const factor = direction === "desc" ? -1 : 1;

    return availableStocks

        .filter(stock => {

            const name = stock.company_name
                .toLocaleLowerCase("de-DE");

            const ticker = stock.ticker
                .toLocaleLowerCase("de-DE");

            return name.includes(search) ||
                ticker.includes(search);

        })

        .sort((first, second) => {

            if (field === "company_name") {

                return factor * first.company_name
                    .localeCompare(
                        second.company_name,
                        "de-DE"
                    );

            }

            const a = toNumber(first[field]);

            const b = toNumber(second[field]);

            if (a === null && b === null) {

                return 0;

            }

            if (a === null) {

                return 1;

            }

            if (b === null) {

                return -1;

            }

            return factor * (a - b);

        });

}


/**
 * Erstellt eine Tabellenzelle.
 *
 * Test:
 * - Ein Text wird korrekt eingefuegt.
 * - Eine CSS-Klasse wird korrekt gesetzt.
 */
function createStockCell(row, value, className = "") {

    const cell = document.createElement("td");

    cell.textContent = value;

    if (className) {

        cell.className = className;

    }

    row.appendChild(cell);

    return cell;

}


/**
 * Weist einer Aktie eine stabile Diagrammfarbe zu.
 *
 * Test:
 * - Eine neue Aktie erhaelt eine Farbe.
 * - Dieselbe Aktie behaelt ihre Farbe.
 */
function getStockColor(stockId) {

    if (!stockColors.has(stockId)) {

        const index = stockColors.size %
            STOCK_CHART_COLORS.length;

        stockColors.set(
            stockId,
            STOCK_CHART_COLORS[index]
        );

    }

    return stockColors.get(stockId);

}


/**
 * Aendert die Auswahl einer Aktie.
 *
 * Test:
 * - Eine ausgewaehlte Aktie wird hinzugefuegt.
 * - Eine abgewaehlte Aktie wird entfernt.
 */
function changeStockSelection(stockId, checked) {

    if (checked) {

        selectedStocks.add(stockId);

        getStockColor(stockId);

    } else {

        selectedStocks.delete(stockId);

    }

    updateSelectionCount();

    requestStockHistory();

}


/**
 * Aktualisiert die Anzahl ausgewaehlter Aktien.
 *
 * Test:
 * - Ohne Auswahl wird 0 angezeigt.
 * - Bei zwei Aktien wird 2 angezeigt.
 */
function updateSelectionCount() {

    document.getElementById(
        "selected-stock-count"
    ).textContent =
        `${selectedStocks.size} Aktien ausgewählt`;

}


/**
 * Erstellt eine Tabellenzeile fuer eine Aktie.
 *
 * Test:
 * - Alle neun Tabellenzellen werden erstellt.
 * - Fehlende Kennzahlen erscheinen als Gedankenstrich.
 * - Negative Kursveraenderungen werden rot dargestellt.
 * - Nicht aktuelle Kurse erhalten einen Hinweis.
 */
function createStockRow(stock) {

    const row = document.createElement("tr");

    const selectionCell = createStockCell(row, "");

    const checkbox = document.createElement("input");

    checkbox.type = "checkbox";

    checkbox.checked = selectedStocks.has(
        stock.stock_id
    );

    checkbox.dataset.stockId = stock.stock_id;

    checkbox.setAttribute(
        "aria-label",
        `${stock.company_name} vergleichen`
    );

    checkbox.addEventListener("change", () => {

        changeStockSelection(
            stock.stock_id,
            checkbox.checked
        );

    });

    selectionCell.appendChild(checkbox);

    createStockCell(row, stock.company_name);

    createStockCell(row, stock.ticker);

    const priceCell = createStockCell(
        row,
        formatCurrency(stock.current_price),
        "numeric"
    );

    if (!stock.stock_data_current) {

        const warning = document.createElement("span");

        warning.className = "stock-data-warning";

        warning.textContent = "Nicht aktuell";

        priceCell.appendChild(warning);

    }

    priceCell.title =
        "Letzte Kursaktualisierung: " +
        formatDateTime(stock.last_updated);

    createStockCell(
        row,
        formatCurrency(stock.price_change, true),
        "numeric " + getValueClass(stock.price_change)
    );

    createStockCell(
        row,
        formatPercentage(
            stock.price_change_percentage,
            true
        ),
        "numeric " +
        getValueClass(stock.price_change_percentage)
    );

    createStockCell(
        row,
        formatCurrency(stock.annual_dividend),
        "numeric"
    );

    createStockCell(
        row,
        formatPercentage(stock.dividend_yield),
        "numeric"
    );

    const actionCell = createStockCell(row, "");

    const buyLink = document.createElement("a");

    buyLink.className = "button button-primary";

    buyLink.textContent = "Kaufen";

    buyLink.href = `/stocks/${stock.stock_id}/buy`;

    buyLink.setAttribute(
        "aria-label",
        `${stock.company_name} kaufen`
    );

    actionCell.appendChild(buyLink);

    return row;

}


/**
 * Stellt die gefilterte Aktienliste dar.
 *
 * Test:
 * - Drei Aktien erzeugen drei Tabellenzeilen.
 * - Eine erfolglose Suche erzeugt einen Hinweis.
 * - Ausgewaehlte Aktien bleiben markiert.
 */
function renderStockTable() {

    const body = document.getElementById(
        "stock-table-body"
    );

    const focusedStockId =
        document.activeElement?.dataset.stockId;

    const stocks = getVisibleStocks();

    body.replaceChildren();

    for (const stock of stocks) {

        body.appendChild(
            createStockRow(stock)
        );

    }

    if (focusedStockId) {

        const checkbox = Array.from(
            body.querySelectorAll("input[type='checkbox']")
        ).find(element =>
            element.dataset.stockId === focusedStockId
        );

        checkbox?.focus({preventScroll: true});

    }

    const empty = document.getElementById(
        "stock-empty"
    );

    empty.hidden = stocks.length > 0;

    empty.textContent = availableStocks.length === 0
        ? "Es sind noch keine Aktieninformationen vorhanden."
        : "Keine passenden Aktien gefunden.";

    document.getElementById(
        "stock-count"
    ).textContent =
        `${stocks.length} von ${availableStocks.length} Aktien`;

    updateSelectionCount();

}


/**
 * Ruft die aktuelle Aktienliste ab.
 *
 * Test:
 * - Erfolgreiche Anfragen aktualisieren die Tabelle.
 * - Fehlgeschlagene Anfragen erhalten vorhandene Daten.
 * - Eine leere Aktienliste zeigt eine Fehlermeldung, die auf die
 *   nicht möglichen Käufe und Verkäufe hinweist.
 * - Parallele Aktienanfragen werden verhindert.
 */
async function refreshStocks() {

    if (!stocksActive || stocksRunning) {

        return;

    }

    stocksRunning = true;

    try {

        const data = await apiRequest("/stocks");

        if (!Array.isArray(data)) {

            throw new Error("Ungültige Aktieninformationen.");

        }

        if (!stocksActive) {

            return;

        }

        availableStocks = data;

        let selectionChanged = false;

        for (const id of selectedStocks) {

            if (!availableStocks.some(
                stock => stock.stock_id === id
            )) {

                selectedStocks.delete(id);

                selectionChanged = true;

            }

        }

        renderStockTable();

        if (selectionChanged) {

            requestStockHistory();

        }

        const stale = availableStocks.some(
            stock => !stock.stock_data_current
        );

        if (availableStocks.length === 0) {

            setStockMessage(
                "stocks-status",
                "Es sind keine Aktieninformationen vorhanden. " +
                "Aktienkäufe und -verkäufe sind deshalb nicht " +
                "möglich. Bitte versuche es später erneut.",
                "error"
            );

        } else {

            setStockMessage(
                "stocks-status",
                stale
                    ? "Einige Aktienkurse sind nicht aktuell."
                    : ""
            );

        }

        document.getElementById(
            "stock-updated"
        ).textContent =
            "Zuletzt aktualisiert: " +
            formatDateTime(new Date().toISOString());

    } catch (error) {

        if (stocksActive && error.status !== 401) {

            setStockMessage(
                "stocks-status",
                "Aktieninformationen konnten nicht " +
                "aktualisiert werden. " +
                "Angezeigte Daten können veraltet sein.",
                "error"
            );

            if (availableStocks.length === 0) {

                setStockMessage(
                    "stock-empty",
                    "Keine Aktieninformationen verfügbar."
                );

            }

        }

    } finally {

        stocksRunning = false;

        if (stocksActive) {

            stockTimer = setTimeout(
                refreshStocks,
                STOCK_INTERVAL
            );

        }

    }

}


/**
 * Ermittelt den Zeitraum historischer Kursdaten.
 *
 * Test:
 * - Eine Woche umfasst sieben Tage.
 * - Ein Monat umfasst einen Kalendermonat.
 * - Monatsenden werden korrekt behandelt.
 */
function getHistoryPeriod(period, now = new Date()) {

    const end = new Date(now.getTime());

    const start = new Date(now.getTime());

    if (period === "week") {

        start.setUTCDate(
            start.getUTCDate() - 7
        );

    } else {

        const months = {
            month: 1,
            halfyear: 6,
            year: 12
        };

        const day = start.getUTCDate();

        start.setUTCDate(1);

        start.setUTCMonth(
            start.getUTCMonth() -
            (months[period] || 1)
        );

        const lastDay = new Date(start.getTime());

        lastDay.setUTCMonth(
            lastDay.getUTCMonth() + 1,
            0
        );

        start.setUTCDate(
            Math.min(day, lastDay.getUTCDate())
        );

    }

    return {
        start_date: start.toISOString(),
        end_date: end.toISOString()
    };

}


/**
 * Bereitet historische Aktienkurse fuer Diagramme auf.
 *
 * Test:
 * - Historische Werte werden chronologisch sortiert.
 * - Ein Performancewert von 0 bleibt erhalten.
 * - Ungueltige Zeitpunkte werden ausgeschlossen.
 */
function prepareStockHistory(history, field) {

    if (!Array.isArray(history)) {

        return [];

    }

    return history

        .map(entry => ({

            x: Date.parse(entry.recorded_at),

            y: toNumber(entry[field])

        }))

        .filter(entry =>

            Number.isFinite(entry.x) &&
            entry.y !== null

        )

        .sort((first, second) => first.x - second.x);

}


/**
 * Erstellt einen Datensatz fuer eine Aktie.
 *
 * Test:
 * - Der Datensatz enthaelt den Unternehmensnamen.
 * - Beide Diagramme verwenden dieselbe Aktienfarbe.
 */
function createStockDataset(stock, history, field) {

    const color = getStockColor(stock.stock_id);

    return {

        label: `${stock.company_name} (${stock.ticker})`,

        data: prepareStockHistory(history, field),

        borderColor: color,

        backgroundColor: color,

        borderWidth: 2,

        pointRadius: 2,

        pointHoverRadius: 5,

        tension: 0,

        fill: false

    };

}


/**
 * Formatiert einen Zeitpunkt fuer die Diagrammachse.
 *
 * Test:
 * - Ein gueltiger Zeitpunkt ergibt ein deutsches Datum.
 * - Ein ungueltiger Zeitpunkt ergibt einen Gedankenstrich.
 */
function formatStockChartDate(value) {

    const date = new Date(value);

    if (!Number.isFinite(date.getTime())) {

        return "–";

    }

    return new Intl.DateTimeFormat(
        "de-DE",
        {
            timeZone: "Europe/Berlin",
            day: "2-digit",
            month: "2-digit",
            year: "2-digit"
        }
    ).format(date);

}


/**
 * Erstellt oder aktualisiert ein Kursdiagramm.
 *
 * Test:
 * - Ohne vorhandenes Diagramm wird ein neues erstellt.
 * - Ein vorhandenes Diagramm wird aktualisiert.
 * - Prozent- und Euroachsen werden korrekt formatiert.
 */
function updateStockChart(
    chart,
    canvasId,
    datasets,
    percentage
) {

    if (chart) {

        chart.data.datasets = datasets;

        chart.update("none");

        return chart;

    }

    const canvas = document.getElementById(canvasId);

    return new Chart(canvas, {

        type: "line",

        data: {

            datasets: datasets

        },

        options: {

            responsive: true,

            maintainAspectRatio: false,

            animation: false,

            interaction: {

                mode: "nearest",

                intersect: false

            },

            plugins: {

                legend: {

                    position: "bottom"

                },

                tooltip: {

                    callbacks: {

                        title: items =>

                            formatDateTime(
                                new Date(
                                    items[0].parsed.x
                                ).toISOString()
                            ),

                        label: context =>

                            context.dataset.label + ": " +

                            (
                                percentage

                                    ? formatPercentage(
                                        context.parsed.y,
                                        true
                                    )

                                    : formatCurrency(
                                        context.parsed.y
                                    )
                            )

                    }

                }

            },

            scales: {

                x: {

                    type: "linear",

                    ticks: {

                        maxTicksLimit: 7,

                        callback: formatStockChartDate

                    }

                },

                y: {

                    ticks: {

                        callback: value =>

                            percentage

                                ? formatPercentage(value)

                                : formatCurrency(value)

                    }

                }

            }

        }

    });

}


/**
 * Entfernt vorhandene Kursdiagramme.
 *
 * Test:
 * - Beide vorhandenen Diagramme werden freigegeben.
 * - Ohne Diagramme tritt kein Fehler auf.
 */
function destroyStockCharts() {

    if (performanceChart) {

        performanceChart.destroy();

        performanceChart = null;

    }

    if (priceChart) {

        priceChart.destroy();

        priceChart = null;

    }

    document.getElementById(
        "stock-charts"
    ).hidden = true;

}


/**
 * Stellt die historischen Daten ausgewaehlter Aktien dar.
 *
 * Test:
 * - Zwei Aktien erzeugen zwei Datensaetze je Diagramm.
 * - Fehlende Historien erzeugen einen Hinweis.
 * - Ohne Chart.js erscheint eine Fehlermeldung.
 */
function renderStockHistory(results) {

    const performanceDatasets = [];

    const priceDatasets = [];

    const missing = [];

    for (const result of results) {

        if (result.error || result.history.length === 0) {

            missing.push(result.stock.company_name);

            continue;

        }

        const performance = createStockDataset(
            result.stock,
            result.history,
            "performance_percentage"
        );

        const prices = createStockDataset(
            result.stock,
            result.history,
            "price"
        );

        if (performance.data.length === 0 ||
            prices.data.length === 0) {

            missing.push(result.stock.company_name);

            continue;

        }

        performanceDatasets.push(performance);

        priceDatasets.push(prices);

    }

    if (priceDatasets.length === 0) {

        destroyStockCharts();

        setStockMessage(
            "stock-history-status",
            "Keine historischen Kursdaten verfügbar."
        );

        return;

    }

    if (typeof Chart === "undefined") {

        destroyStockCharts();

        setStockMessage(
            "stock-history-status",
            "Die Diagrammbibliothek konnte nicht geladen werden."
        );

        return;

    }

    document.getElementById(
        "stock-charts"
    ).hidden = false;

    performanceChart = updateStockChart(
        performanceChart,
        "stock-performance-chart",
        performanceDatasets,
        true
    );

    priceChart = updateStockChart(
        priceChart,
        "stock-price-chart",
        priceDatasets,
        false
    );

    setStockMessage(
        "stock-history-status",
        missing.length > 0
            ? "Keine historischen Daten für: " +
                missing.join(", ")
            : ""
    );

}


/**
 * Ruft die Historie einer einzelnen Aktie ab.
 *
 * Test:
 * - Der Endpunkt enthaelt die korrekte Aktien-ID.
 * - Start- und Enddatum werden uebermittelt.
 * - Fehler werden als Ergebnis zurueckgegeben.
 */
async function fetchStockHistory(stock, query) {

    try {

        const history = await apiRequest(
            `/stocks/${stock.stock_id}/history?${query}`
        );

        if (!Array.isArray(history)) {

            throw new Error("Ungültige Kursdaten.");

        }

        return {

            stock,

            history,

            error: null

        };

    } catch (error) {

        return {

            stock,

            history: [],

            error

        };

    }

}


/**
 * Aktualisiert die historischen Kursdiagramme.
 *
 * Test:
 * - Jede ausgewaehlte Aktie wird separat abgefragt.
 * - Veraltete Antworten werden nicht dargestellt.
 * - Parallele Aktualisierungsvorgaenge werden verhindert.
 */
async function refreshStockHistory() {

    if (
        !stocksActive ||
        stockHistoryRunning ||
        selectedStocks.size === 0
    ) {

        return;

    }

    stockHistoryRunning = true;

    const version = stockHistoryVersion;

    const period = document.getElementById(
        "history-period"
    ).value;

    const query = new URLSearchParams(
        getHistoryPeriod(period)
    ).toString();

    const stocks = availableStocks.filter(
        stock => selectedStocks.has(stock.stock_id)
    );

    try {

        const results = await Promise.all(
            stocks.map(stock =>
                fetchStockHistory(stock, query)
            )
        );

        if (
            stocksActive &&
            version === stockHistoryVersion &&
            getSessionToken()
        ) {

            renderStockHistory(results);

        }

    } catch (error) {

        if (
            stocksActive &&
            version === stockHistoryVersion
        ) {

            setStockMessage(
                "stock-history-status",
                "Historische Kursdaten konnten nicht dargestellt werden."
            );

        }

    } finally {

        stockHistoryRunning = false;

        if (stocksActive && selectedStocks.size > 0) {

            if (version !== stockHistoryVersion) {

                refreshStockHistory();

            } else {

                stockHistoryTimer = setTimeout(
                    refreshStockHistory,
                    STOCK_HISTORY_INTERVAL
                );

            }

        }

    }

}


/**
 * Startet eine Aktualisierung nach einer Auswahl.
 *
 * Test:
 * - Eine neue Auswahl startet den Datenabruf.
 * - Ohne Auswahl werden die Diagramme entfernt.
 * - Eine Zeitraumänderung verwirft alte Antworten.
 */
function requestStockHistory() {

    stockHistoryVersion += 1;

    clearTimeout(stockHistoryTimer);

    stockHistoryTimer = null;

    destroyStockCharts();

    if (selectedStocks.size === 0) {

        setStockMessage(
            "stock-history-status",
            "Bitte wähle mindestens eine Aktie aus."
        );

        return;

    }

    setStockMessage(
        "stock-history-status",
        "Historische Kursdaten werden geladen ..."
    );

    refreshStockHistory();

}


/**
 * Hebt die gesamte Aktienauswahl auf.
 *
 * Test:
 * - Alle ausgewaehlten Aktien werden entfernt.
 * - Die Kontrollkaestchen werden zurueckgesetzt.
 */
function clearStockSelection() {

    selectedStocks.clear();

    renderStockTable();

    requestStockHistory();

}


/**
 * Startet die Aktienuebersicht.
 *
 * Test:
 * - Die Aktienliste wird unmittelbar geladen.
 * - Ohne gueltige Sitzung erfolgt kein Abruf.
 */
function startStocks() {

    if (stocksActive || !getSessionToken()) {

        return;

    }

    stocksActive = true;

    refreshStocks();

    requestStockHistory();

}


/**
 * Verknuepft die Eingabeelemente mit ihren Funktionen.
 *
 * Test:
 * - Eine Suche aktualisiert die Tabelle.
 * - Eine Zeitraumänderung aktualisiert die Historie.
 */
function initializeStocks() {

    document.getElementById(
        "stock-search"
    ).addEventListener("input", renderStockTable);

    document.getElementById(
        "stock-sort"
    ).addEventListener("change", renderStockTable);

    document.getElementById(
        "history-period"
    ).addEventListener("change", requestStockHistory);

    document.getElementById(
        "clear-stock-selection"
    ).addEventListener("click", clearStockSelection);

    startStocks();

}


/**
 * Beendet die automatische Aktualisierung.
 *
 * Test:
 * - Beide Aktualisierungstimer werden beendet.
 * - Die Diagramme werden freigegeben.
 */
function stopStocks() {

    stocksActive = false;

    stockHistoryVersion += 1;

    clearTimeout(stockTimer);

    clearTimeout(stockHistoryTimer);

    stockTimer = null;

    stockHistoryTimer = null;

    destroyStockCharts();

}


/**
 * Startet eine wiederhergestellte Aktienuebersicht.
 *
 * Test:
 * - Eine wiederhergestellte Seite startet den Abruf.
 * - Ein normaler Aufruf startet keinen weiteren Abruf.
 */
function restoreStocks(event) {

    if (event.persisted) {

        startStocks();

    }

}


document.addEventListener(
    "DOMContentLoaded",
    initializeStocks
);

window.addEventListener(
    "pagehide",
    stopStocks
);

window.addEventListener(
    "pageshow",
    restoreStocks
);


// End of module
