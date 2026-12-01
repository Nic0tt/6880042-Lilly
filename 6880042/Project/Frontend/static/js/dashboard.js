
/*
    Modulbeschreibung:
    Abruf, Darstellung und automatische Aktualisierung
    der Dashboard-Kennzahlen und Portfoliohistorie.

    author: Lilly Dürr
    date: 2026-11-17
    version: 1.0.0
    licence: All rights reserved

    KI-Unterstützung: KI-054
*/

"use strict";


const DASHBOARD_INTERVAL = 20000;

const HISTORY_INTERVAL = 60000;

let dashboardTimer = null;

let historyTimer = null;

let dashboardRunning = false;

let historyRunning = false;

let dashboardActive = false;

let portfolioChart = null;


/**
 * Aktualisiert den Text eines HTML-Elements.
 *
 * Test:
 * - Ein vorhandenes Element erhaelt den neuen Text.
 * - Ein fehlendes Element verursacht keinen Fehler.
 */
function setDashboardText(id, value) {

    const element = document.getElementById(id);

    if (element) {

        element.textContent = value;

    }

}


/**
 * Zeigt einen finanziellen Wert mit passender Farbe an.
 *
 * Test:
 * - Ein positiver Gewinn wird gruen dargestellt.
 * - Ein negativer Verlust wird rot dargestellt.
 * - Ein fehlender Wert wird neutral dargestellt.
 */
function renderProfitValue(id, value, percentage = false) {

    const element = document.getElementById(id);

    if (!element) {

        return;

    }

    element.textContent = percentage
        ? formatPercentage(value, true)
        : formatCurrency(value, true);

    element.classList.remove(
        "positive",
        "negative",
        "neutral"
    );

    element.classList.add(
        getValueClass(value)
    );

}


/**
 * Aktualisiert die Ausgabendeckung.
 *
 * Test:
 * - 25 Prozent erzeugen einen zu 25 Prozent
 *   gefuellten Fortschrittsbalken.
 * - 150 Prozent werden numerisch vollstaendig angezeigt.
 * - Der Balken bleibt bei maximal 100 Prozent.
 * - Ohne Ausgaben fordert ein Hinweis zum Hinterlegen auf und ein
 *   Button führt zu den Einstellungen.
 * - Mit Ausgaben ist der Button ausgeblendet.
 */
function renderCoverage(data) {

    const ratio = toNumber(
        data.coverage_ratio
    );

    const expenses = toNumber(
        data.total_monthly_expenses
    );

    const progress = document.getElementById(
        "coverage-progress"
    );

    const fill = document.getElementById(
        "coverage-fill"
    );

    const hint = document.getElementById(
        "coverage-hint"
    );

    setDashboardText(
        "coverage-ratio",
        formatPercentage(ratio)
    );

    setDashboardText(
        "coverage-description",
        "Monatliche Ausgaben: " +
        formatCurrency(expenses)
    );

    const fillWidth = ratio === null
        ? 0
        : Math.max(0, Math.min(100, ratio));

    fill.style.width = `${fillWidth}%`;

    progress.removeAttribute(
        "aria-valuenow"
    );

    if (ratio !== null) {

        progress.setAttribute(
            "aria-valuenow",
            String(fillWidth)
        );

    }

    progress.setAttribute(
        "aria-valuetext",
        ratio === null
            ? "Nicht verfügbar"
            : formatPercentage(ratio)
    );

    hint.hidden = true;

    hint.textContent = "";

    const action = document.getElementById(
        "coverage-action"
    );

    action.hidden = expenses !== 0;

    if (expenses === 0) {

        hint.textContent =
            "Bitte hinterlege deine monatlichen Ausgaben, " +
            "damit die Ausgabendeckung berechnet werden kann.";

        hint.hidden = false;

    } else if (ratio === null) {

        hint.textContent =
            "Die Ausgabendeckung kann momentan nicht berechnet werden.";

        hint.hidden = false;

    }

}


/**
 * Zeigt eine Dashboard-spezifische Meldung an.
 *
 * Test:
 * - Eine Warnung wird sichtbar dargestellt.
 * - Ein leerer Text blendet die Meldung aus.
 */
function setDashboardStatus(message, type = "warning") {

    const element = document.getElementById(
        "dashboard-status"
    );

    element.className = `message message-${type}`;

    element.textContent = message;

    element.hidden = !message;

}


/**
 * Stellt die vom Backend gelieferten Kennzahlen dar.
 *
 * Test:
 * - Ein Guthaben von 13000 wird korrekt formatiert.
 * - Ein leeres Portfolio zeigt 0 Euro.
 * - Nicht aktuelle Kursdaten erzeugen eine Warnung.
 * - Fehlende Dividendeninformationen werden angezeigt.
 * - Investiertes Kapital und realisierter Gewinn werden angezeigt,
 *   ein realisierter Verlust wird rot dargestellt.
 * - Eine unbekannte monatliche Dividende wird als Gedankenstrich
 *   und nicht als 0 Euro dargestellt.
 */
function renderDashboard(data) {

    setDashboardText(
        "cash-balance",
        formatCurrency(data.cash_balance)
    );

    setDashboardText(
        "invested-capital",
        formatCurrency(data.invested_capital)
    );

    setDashboardText(
        "portfolio-value",
        formatCurrency(data.portfolio_value)
    );

    renderProfitValue(
        "profit-loss",
        data.unrealized_profit_loss
    );

    renderProfitValue(
        "realized-profit-loss",
        data.realized_profit_loss
    );

    setDashboardText(
        "monthly-dividends",
        formatCurrency(data.monthly_net_dividends)
    );

    renderProfitValue(
        "profit-loss-percentage",
        data.unrealized_profit_loss_percentage,
        true
    );

    renderCoverage(data);

    const warnings = [];

    if (data.stock_data_current === false) {

        warnings.push(
            "Die verfügbaren Aktienkurse sind nicht aktuell."
        );

    }

    if (data.dividend_data_current === false) {

        warnings.push(
            "Die Dividendeninformationen sind nicht vollständig oder nicht aktuell."
        );

    }

    setDashboardStatus(
        warnings.join(" ")
    );

    setDashboardText(
        "last-updated",
        "Zuletzt aktualisiert: " +
        formatDateTime(new Date().toISOString())
    );

}


/**
 * Ruft die aktuellen Dashboard-Kennzahlen ab.
 *
 * Test:
 * - Eine erfolgreiche Anfrage aktualisiert die Werte.
 * - Ein Kommunikationsfehler erzeugt eine Fehlermeldung.
 * - Eine bereits laufende Anfrage wird nicht wiederholt.
 */
async function refreshDashboard() {

    if (
        !dashboardActive ||
        dashboardRunning
    ) {

        return;

    }

    dashboardRunning = true;

    try {

        const data = await apiRequest(
            "/dashboard"
        );

        if (dashboardActive) {

            renderDashboard(data);

        }

    } catch (error) {

        if (
            dashboardActive &&
            error.status !== 401
        ) {

            setDashboardStatus(
                "Aktualisierung fehlgeschlagen. " +
                "Angezeigte Werte können veraltet sein. " +
                error.message,
                "error"
            );

        }

    } finally {

        dashboardRunning = false;

        if (dashboardActive) {

            dashboardTimer = setTimeout(
                refreshDashboard,
                DASHBOARD_INTERVAL
            );

        }

    }

}


/**
 * Bereitet historische Portfoliowerte fuer das Diagramm auf.
 *
 * Test:
 * - Unsortierte Zeitpunkte werden chronologisch sortiert.
 * - Fehlende oder ungueltige Werte werden ausgeschlossen.
 * - Ein Portfoliowert von 0 bleibt erhalten.
 */
function prepareHistory(history) {

    if (!Array.isArray(history)) {

        return [];

    }

    return history

        .map(entry => ({

            timestamp: Date.parse(
                entry.recorded_at
            ),

            value: toNumber(
                entry.portfolio_value
            )

        }))

        .filter(entry =>

            Number.isFinite(entry.timestamp) &&
            entry.value !== null

        )

        .sort((first, second) =>

            first.timestamp - second.timestamp

        );

}


/**
 * Zeigt den Status der Portfoliohistorie an.
 *
 * Test:
 * - Ein leerer Datenbestand erzeugt einen Hinweis.
 * - Ein leerer Meldungstext blendet den Hinweis aus.
 */
function setHistoryStatus(message) {

    const element = document.getElementById(
        "history-status"
    );

    element.textContent = message;

    element.hidden = !message;

}


/**
 * Erstellt oder aktualisiert das Portfolio-Diagramm.
 *
 * Test:
 * - Ein gueltiger Datensatz erzeugt ein Liniendiagramm.
 * - Weitere Datensaetze aktualisieren das Diagramm.
 * - Ein leerer Datenbestand erzeugt einen Hinweis.
 * - Eine fehlende Chart.js-Bibliothek wird behandelt.
 */
function renderHistory(history) {

    const entries = prepareHistory(history);

    const container = document.getElementById(
        "portfolio-chart-container"
    );

    const summary = document.getElementById(
        "history-summary"
    );

    if (entries.length === 0) {

        container.hidden = true;

        summary.hidden = true;

        if (portfolioChart) {

            portfolioChart.destroy();

            portfolioChart = null;

        }

        setHistoryStatus(
            "Es sind noch keine historischen Portfoliowerte vorhanden."
        );

        return;

    }

    const latest = entries[entries.length - 1];

    summary.textContent =
        "Letzter gespeicherter Portfoliowert: " +
        formatCurrency(latest.value) +
        " am " +
        formatDateTime(
            new Date(latest.timestamp).toISOString()
        );

    summary.hidden = false;

    if (typeof Chart === "undefined") {

        container.hidden = true;

        setHistoryStatus(
            "Die Diagrammbibliothek konnte nicht geladen werden."
        );

        return;

    }

    setHistoryStatus("");

    container.hidden = false;

    const points = entries.map(entry => ({

        x: entry.timestamp,

        y: entry.value

    }));

    if (portfolioChart) {

        portfolioChart.data.datasets[0].data = points;

        portfolioChart.update("none");

        return;

    }

    const styles = getComputedStyle(
        document.documentElement
    );

    const primaryColor = styles.getPropertyValue(
        "--color-primary"
    ).trim();

    const lightColor = styles.getPropertyValue(
        "--color-primary-light"
    ).trim();

    const canvas = document.getElementById(
        "portfolio-chart"
    );

    portfolioChart = new Chart(canvas, {

        type: "line",

        data: {

            datasets: [{

                label: "Depotwert",

                data: points,

                borderColor: primaryColor,

                backgroundColor: lightColor,

                borderWidth: 2,

                pointRadius: 3,

                pointHoverRadius: 5,

                fill: true,

                tension: 0

            }]

        },

        options: {

            responsive: true,

            maintainAspectRatio: false,

            animation: false,

            plugins: {

                legend: {

                    display: false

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

                            "Depotwert: " +
                            formatCurrency(
                                context.parsed.y
                            )

                    }

                }

            },

            scales: {

                x: {

                    type: "linear",

                    ticks: {

                        maxTicksLimit: 7,

                        callback: value =>

                            new Intl.DateTimeFormat(
                                "de-DE",
                                {
                                    timeZone: "Europe/Berlin",
                                    day: "2-digit",
                                    month: "2-digit",
                                    year: "2-digit"
                                }
                            ).format(new Date(value))

                    }

                },

                y: {

                    beginAtZero: true,

                    ticks: {

                        callback: value =>

                            formatCurrency(value)

                    }

                }

            }

        }

    });

}


/**
 * Ruft die historische Portfolioentwicklung ab.
 *
 * Test:
 * - Eine erfolgreiche Anfrage aktualisiert das Diagramm.
 * - Eine fehlgeschlagene Anfrage erzeugt einen Hinweis.
 * - Parallele Historienanfragen werden verhindert.
 */
async function refreshHistory() {

    if (
        !dashboardActive ||
        historyRunning
    ) {

        return;

    }

    historyRunning = true;

    try {

        const history = await apiRequest(
            "/portfolio/history"
        );

        if (dashboardActive) {

            renderHistory(history);

        }

    } catch (error) {

        if (
            dashboardActive &&
            error.status !== 401
        ) {

            setHistoryStatus(
                "Portfoliohistorie konnte nicht aktualisiert werden. " +
                "Angezeigte Daten können veraltet sein."
            );

        }

    } finally {

        historyRunning = false;

        if (dashboardActive) {

            historyTimer = setTimeout(
                refreshHistory,
                HISTORY_INTERVAL
            );

        }

    }

}


/**
 * Startet die Aktualisierung des Dashboards.
 *
 * Test:
 * - Beide Datenquellen werden sofort abgefragt.
 * - Ohne Sitzung wird keine Datenanfrage ausgefuehrt.
 * - Ein zweiter Start erzeugt keine weiteren Timer.
 */
function initializeDashboard() {

    if (
        dashboardActive ||
        !getSessionToken()
    ) {

        return;

    }

    dashboardActive = true;

    refreshDashboard();

    refreshHistory();

}


/**
 * Beendet die Aktualisierung beim Verlassen der Seite.
 *
 * Test:
 * - Beide Aktualisierungstimer werden entfernt.
 * - Das Diagramm wird freigegeben.
 * - Laufende Anfragen erzeugen keine neuen Timer.
 */
function stopDashboard() {

    dashboardActive = false;

    clearTimeout(dashboardTimer);

    clearTimeout(historyTimer);

    dashboardTimer = null;

    historyTimer = null;

    if (portfolioChart) {

        portfolioChart.destroy();

        portfolioChart = null;

    }

}


/**
 * Startet das Dashboard nach einer Seitenwiederherstellung.
 *
 * Test:
 * - Eine wiederhergestellte Seite startet die Aktualisierung.
 * - Ein normaler Seitenaufruf erzeugt keine weiteren Timer.
 */
function restoreDashboard(event) {

    if (event.persisted) {

        initializeDashboard();

    }

}


document.addEventListener(
    "DOMContentLoaded",
    initializeDashboard
);

window.addEventListener(
    "pagehide",
    stopDashboard
);

window.addEventListener(
    "pageshow",
    restoreDashboard
);


// End of module
