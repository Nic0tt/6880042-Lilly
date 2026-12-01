
/*
    Modulbeschreibung:
    Gemeinsame Logik der Kauf- und Verkaufsseite.
    Lädt die Handelsinformationen, prüft die Mengeneingabe,
    zeigt eine Vorschau und führt Käufe und Verkäufe erst
    nach ausdrücklicher Bestätigung von Kurs und Gesamtbetrag
    aus. Bei einer Kursänderung wird die Transaktion nicht
    wiederholt, sondern erneut zur Bestätigung vorgelegt.

    author: Lilly Dürr
    date: 2026-11-27
    version: 1.0.0
    licence: All rights reserved

    KI-Unterstützung: KI-056
*/

"use strict";


/*
    Zustand der Handelsseite.

    price:           bestätigter Kurs in Cent (BigInt) oder null
    maxQuantity:     maximal handelbare Anzahl (BigInt)
    submitting:      verhindert parallele Transaktionen
    locked:          gesperrt nach unklarem Transaktionsergebnis
    loadCounter:     verwirft veraltete Ladeantworten
    pendingPrice:    gemeldeter neuer Kurs in Cent (BigInt) oder null
*/
const TRADE_PRICE_INTERVAL = 20000;

const tradeState = {
    pendingPrice: null,
    mode: null,
    resourceId: null,
    info: null,
    price: null,
    maxQuantity: 0n,
    tradable: false,
    submitting: false,
    locked: false,
    loadCounter: 0
};


/**
 * Wandelt einen API-Geldbetrag in Cent um.
 *
 * Test:
 * - "180.00" ergibt 18000n.
 * - "45.5" ergibt 4550n.
 * - "10.001" und "abc" ergeben null.
 * - null ergibt null.
 */
function parseCents(value) {

    if (typeof value !== "string") {

        return null;

    }

    const match = /^(\d+)(?:\.(\d{1,2})0*)?$/.exec(value);

    if (!match) {

        return null;

    }

    const fraction = (match[2] || "").padEnd(2, "0");

    return BigInt(match[1]) * 100n + BigInt(fraction);

}


/**
 * Wandelt Cent in eine API-konforme Dezimalzeichenkette um.
 *
 * Test:
 * - 18000n ergibt "180.00".
 * - 5n ergibt "0.05".
 */
function centsToDecimalString(cents) {

    const euros = cents / 100n;

    const rest = String(cents % 100n).padStart(2, "0");

    return `${euros}.${rest}`;

}


/**
 * Formatiert einen Centbetrag als Euro-Anzeige.
 *
 * Test:
 * - 18000n ergibt 180,00 Euro.
 * - null ergibt einen Gedankenstrich.
 */
function formatCents(cents) {

    if (cents === null) {

        return "–";

    }

    return formatCurrency(centsToDecimalString(cents));

}


/**
 * Liest ein Element der Handelsseite.
 *
 * Test:
 * - Eine vorhandene ID liefert das Element.
 * - Eine fehlende ID liefert null.
 */
function tradeElement(id) {

    return document.getElementById(id);

}


/**
 * Setzt den Text eines Elements der Handelsseite.
 *
 * Test:
 * - Ein vorhandenes Element erhält den Text.
 * - Ein fehlendes Element verursacht keinen Fehler.
 */
function setTradeText(id, text) {

    const element = tradeElement(id);

    if (element) {

        element.textContent = text;

    }

}


/**
 * Erzeugt eine Zeile einer Beschreibungsliste.
 *
 * Test:
 * - Bezeichnung und Wert werden als Text dargestellt.
 * - Eine Wertklasse färbt den Wert ein.
 */
function createFact(label, value, valueClass = null) {

    const wrapper = document.createElement("div");

    const term = document.createElement("dt");

    const description = document.createElement("dd");

    term.textContent = label;

    description.textContent = value;

    if (valueClass) {

        description.classList.add(valueClass);

    }

    wrapper.append(term, description);

    return wrapper;

}


/**
 * Prüft die eingegebene Aktienanzahl.
 *
 * Test:
 * - "3" ergibt die Anzahl 3n ohne Fehler.
 * - "", "0", "-2", "1,5" und "abc" ergeben einen Fehler.
 * - Eine Anzahl über dem Maximum ergibt einen Fehler.
 */
function readTradeQuantity() {

    const raw = tradeElement("trade-quantity").value.trim();

    if (raw === "") {

        return {value: null, error: null};

    }

    if (!/^[1-9][0-9]{0,17}$/.test(raw)) {

        return {
            value: null,
            error: (
                "Bitte gib eine positive ganze Zahl ein."
            )
        };

    }

    const quantity = BigInt(raw);

    if (quantity > tradeState.maxQuantity) {

        return {
            value: null,
            error: (
                "Die Anzahl überschreitet das Maximum " +
                `von ${tradeState.maxQuantity}.`
            )
        };

    }

    return {value: quantity, error: null};

}


/**
 * Aktualisiert Fehlertext, Gesamtbetrag und Absendebutton.
 *
 * Test:
 * - Eine gültige Anzahl zeigt Gesamtbetrag und aktiviert den Button.
 * - Eine ungültige Anzahl zeigt eine Fehlermeldung.
 * - Ohne gültigen Kurs bleibt der Button gesperrt.
 */
function updateTradeForm() {

    const input = tradeElement("trade-quantity");

    const error = tradeElement("trade-quantity-error");

    const {value, error: message} = readTradeQuantity();

    error.hidden = message === null;

    error.textContent = message || "";

    input.setAttribute("aria-invalid", message ? "true" : "false");

    const total = (
        value !== null && tradeState.price !== null
    )
        ? value * tradeState.price
        : null;

    setTradeText("trade-total", formatCents(total));

    tradeElement("trade-submit").disabled = !(
        tradeState.tradable &&
        !tradeState.locked &&
        !tradeState.submitting &&
        value !== null
    );

    tradeElement("trade-max-button").disabled = !(
        tradeState.tradable &&
        !tradeState.locked &&
        tradeState.maxQuantity > 0n
    );

}


/**
 * Zeigt eine nicht handelbare Ausgangslage an.
 *
 * Test:
 * - Der Begründungstext wird angezeigt.
 * - Das Formular wird ausgeblendet.
 */
function showTradeUnavailable(text) {

    tradeElement("trade-loading").hidden = true;

    tradeElement("trade-content").hidden = true;

    tradeElement("trade-unavailable").hidden = false;

    setTradeText("trade-unavailable-text", text);

}


/**
 * Stellt Kurs- und Bestandsangaben dar.
 *
 * Test:
 * - Unternehmen, Kürzel, Kurs und Maximum werden angezeigt.
 * - Nicht aktuelle Kurse erzeugen einen Warnhinweis und sperren den Handel.
 * - Fehlende Kurse werden als Gedankenstrich dargestellt.
 */
function renderTradeInfo() {

    const info = tradeState.info;

    const stock = info.stock;

    const sell = tradeState.mode === "sell";

    setTradeText("trade-company", stock.company_name);

    setTradeText("trade-ticker", stock.ticker);

    setTradeText("trade-price", formatCents(tradeState.price));

    setTradeText(
        "trade-price-time",
        formatDateTime(stock.last_updated)
    );

    setTradeText("trade-max", String(tradeState.maxQuantity));

    if (sell) {

        const position = info.position;

        setTradeText(
            "trade-purchase-date",
            formatDateTime(position.purchase_date)
        );

        setTradeText(
            "trade-purchase-price",
            formatCurrency(position.purchase_price)
        );

        setTradeText(
            "trade-original-quantity",
            String(position.original_quantity)
        );

        setTradeText(
            "trade-remaining-quantity",
            String(position.remaining_quantity)
        );

    } else {

        setTradeText(
            "trade-balance",
            formatCurrency(info.cash_balance)
        );

    }

    const warning = tradeElement("trade-price-warning");

    if (tradeState.price === null) {

        warning.textContent = (
            "Für diese Aktie liegt kein gültiger Kurs vor. " +
            "Ein Handel ist momentan nicht möglich."
        );

    } else if (!stock.stock_data_current) {

        warning.textContent = (
            "Der Kurs ist nicht aktuell. Ein Handel ist erst " +
            "nach einer erfolgreichen Kursaktualisierung möglich."
        );

    } else {

        warning.textContent = "";

    }

    warning.hidden = warning.textContent === "";

    tradeState.tradable = (
        tradeState.price !== null &&
        stock.stock_data_current === true &&
        tradeState.maxQuantity > 0n
    );

    if (
        tradeState.price !== null &&
        stock.stock_data_current === true &&
        tradeState.maxQuantity === 0n
    ) {

        warning.textContent = sell
            ? "Es sind keine Aktien zum Verkauf verfügbar."
            : (
                "Dein Guthaben reicht für den Kauf " +
                "einer Aktie nicht aus."
            );

        warning.hidden = false;

    }

    updateTradeForm();

}


/**
 * Lädt Handelsinformationen vom Frontend.
 *
 * Test:
 * - Eine bekannte Aktie beziehungsweise Position wird angezeigt.
 * - HTTP 404 zeigt eine Hinweisseite.
 * - Eine veraltete Antwort einer früheren Anfrage wird verworfen.
 */
async function loadTradeInfo() {

    const counter = ++tradeState.loadCounter;

    const endpoint = (
        `/portfolio/${tradeState.mode}/${tradeState.resourceId}`
    );

    let info;

    try {

        info = await apiRequest(endpoint);

    } catch (error) {

        if (counter !== tradeState.loadCounter) {

            return;

        }

        if (error.status === 404) {

            showTradeUnavailable(
                tradeState.mode === "buy"
                    ? "Die Aktie wurde nicht gefunden."
                    : "Die Kaufposition wurde nicht gefunden."
            );

        } else {

            showTradeUnavailable(error.message);

        }

        return;

    }

    if (counter !== tradeState.loadCounter) {

        return;

    }

    const maxValue = (
        tradeState.mode === "buy"
            ? info.max_buyable_quantity
            : info.max_sellable_quantity
    );

    tradeState.info = info;

    tradeState.price = parseCents(info.stock.current_price);

    tradeState.maxQuantity = (
        Number.isInteger(maxValue) && maxValue > 0
    )
        ? BigInt(maxValue)
        : 0n;

    tradeElement("trade-loading").hidden = true;

    tradeElement("trade-unavailable").hidden = true;

    tradeElement("trade-content").hidden = false;

    showPriceChange(null);

    renderTradeInfo();

}


/**
 * Zeigt oder verbirgt den Hinweis auf einen geänderten Kurs.
 *
 * Der angezeigte und bestätigte Kurs bleibt dabei unverändert.
 *
 * Test:
 * - Ein neuer Kurs zeigt den Hinweis mit altem und neuem Kurs.
 * - null verbirgt den Hinweis.
 */
function showPriceChange(newPrice) {

    tradeState.pendingPrice = newPrice;

    const notice = tradeElement("trade-price-change");

    notice.hidden = newPrice === null;

    if (newPrice !== null) {

        setTradeText(
            "trade-price-change-text",
            `Der Kurs hat sich von ${formatCents(tradeState.price)} ` +
            `auf ${formatCents(newPrice)} geändert.`
        );

    }

}


/**
 * Prüft im Hintergrund, ob sich der Kurs geändert hat.
 *
 * Der Kurs wird nur gemeldet, niemals von selbst übernommen. Während
 * eine Transaktion läuft oder der Bestätigungsdialog offen ist, wird
 * nicht geprüft, damit sich Beträge nicht unter dem Benutzer ändern.
 *
 * Test:
 * - Ein abweichender Kurs zeigt den Hinweis, der Kurs bleibt gleich.
 * - Ein gleicher Kurs lässt den Hinweis verschwinden.
 * - Bei offenem Dialog oder laufender Transaktion erfolgt keine Anfrage.
 * - Ein Fehler der Anfrage ändert nichts an der Anzeige.
 */
async function checkTradePrice() {

    if (
        tradeState.info === null ||
        tradeState.submitting ||
        tradeState.locked ||
        tradeElement("trade-dialog").open
    ) {

        return;

    }

    const counter = tradeState.loadCounter;

    let info;

    try {

        info = await apiRequest(
            `/portfolio/${tradeState.mode}/${tradeState.resourceId}`
        );

    } catch (error) {

        return;

    }

    if (
        counter !== tradeState.loadCounter ||
        tradeState.submitting ||
        tradeElement("trade-dialog").open
    ) {

        return;

    }

    const latest = parseCents(info.stock.current_price);

    showPriceChange(
        latest !== null && latest !== tradeState.price
            ? latest
            : null
    );

}


/**
 * Übernimmt den gemeldeten neuen Kurs nach Klick des Benutzers.
 *
 * Test:
 * - Der Kurs, das Maximum und der Gesamtbetrag werden neu berechnet.
 * - Die eingegebene Anzahl bleibt erhalten und wird neu geprüft.
 * - Ohne gemeldeten Kurs passiert nichts.
 */
async function applyPriceChange() {

    if (tradeState.pendingPrice === null) {

        return;

    }

    showPriceChange(null);

    await loadTradeInfo();

}


/**
 * Füllt die Zusammenfassung im Bestätigungsdialog.
 *
 * Test:
 * - Anzahl, Kurs und Gesamtbetrag werden angezeigt.
 * - Ein Hinweis wird bei einer Kursänderung sichtbar.
 */
function renderConfirmation(quantity, notice) {

    const sell = tradeState.mode === "sell";

    const summary = tradeElement("trade-dialog-summary");

    const noticeElement = tradeElement("trade-dialog-notice");

    summary.replaceChildren(
        createFact("Unternehmen", tradeState.info.stock.company_name),
        createFact("Anzahl", String(quantity)),
        createFact("Kurs je Aktie", formatCents(tradeState.price)),
        createFact(
            sell ? "Verkaufserlös" : "Gesamtbetrag",
            formatCents(quantity * tradeState.price)
        )
    );

    noticeElement.textContent = notice || "";

    noticeElement.hidden = !notice;

    tradeElement("trade-dialog-error").hidden = true;

}


/**
 * Schaltet den Dialog zwischen Bereit- und Wartezustand um.
 *
 * Test:
 * - Im Wartezustand sind beide Dialogbuttons gesperrt.
 * - Im Bereitzustand sind beide Dialogbuttons aktiv.
 */
function setTradeBusy(busy) {

    tradeState.submitting = busy;

    tradeElement("trade-dialog-confirm").disabled = busy;

    tradeElement("trade-dialog-cancel").disabled = busy;

    updateTradeForm();

}


/**
 * Öffnet den Bestätigungsdialog.
 *
 * Test:
 * - Eine gültige Anzahl öffnet den Dialog.
 * - Eine ungültige Anzahl öffnet keinen Dialog.
 */
function openTradeConfirmation(notice = null) {

    const {value} = readTradeQuantity();

    if (value === null || !tradeState.tradable) {

        return;

    }

    renderConfirmation(value, notice);

    const dialog = tradeElement("trade-dialog");

    if (!dialog.open) {

        dialog.showModal();

    }

}


/**
 * Zeigt das Ergebnis einer erfolgreichen Transaktion.
 *
 * Test:
 * - Kauf zeigt Anzahl, Kurs und Gesamtbetrag.
 * - Verkauf zeigt zusätzlich den realisierten Gewinn in Euro und Prozent.
 */
function showTradeResult(transaction) {

    const sell = tradeState.mode === "sell";

    const facts = [
        createFact("Unternehmen", transaction.company_name),
        createFact("Anzahl", String(transaction.quantity)),
        createFact(
            "Ausgeführter Kurs",
            formatCurrency(transaction.transaction_price)
        ),
        createFact(
            sell ? "Verkaufserlös" : "Gesamtbetrag",
            formatCurrency(transaction.total_amount)
        ),
        createFact(
            "Zeitpunkt",
            formatDateTime(transaction.transaction_date)
        )
    ];

    if (sell) {

        const valueClass = getValueClass(
            transaction.realized_profit_loss
        );

        facts.push(
            createFact(
                "Realisierter Gewinn/Verlust",
                formatCurrency(transaction.realized_profit_loss, true),
                valueClass
            ),
            createFact(
                "Realisierter Gewinn/Verlust in %",
                formatPercentage(
                    transaction.realized_profit_loss_percentage,
                    true
                ),
                valueClass
            )
        );

    }

    tradeElement("trade-result-facts").replaceChildren(...facts);

    tradeElement("trade-content").hidden = true;

    tradeElement("trade-result").hidden = false;

}


/**
 * Zeigt eine Dialogfehlermeldung.
 *
 * Test:
 * - Der Text wird im Dialog sichtbar.
 * - HTML-Zeichen werden als Text dargestellt.
 */
function showDialogError(message) {

    const element = tradeElement("trade-dialog-error");

    element.textContent = message;

    element.hidden = false;

}


/**
 * Verarbeitet eine Kursänderung ohne automatische Transaktion.
 *
 * Test:
 * - Der neue Kurs und das neue Maximum werden übernommen.
 * - Eine weiterhin gültige Anzahl erfordert eine erneute Bestätigung.
 * - Eine zu große Anzahl schließt den Dialog mit Fehlermeldung.
 */
function handlePriceChanged(details) {

    const newPrice = parseCents(details && details.current_price);

    const oldPrice = tradeState.price;

    if (newPrice === null) {

        tradeElement("trade-dialog").close();

        showMessage(
            "Der aktuelle Kurs konnte nicht ermittelt werden.",
            "error"
        );

        return;

    }

    const maxValue = details.max_quantity;

    tradeState.price = newPrice;

    tradeState.maxQuantity = (
        Number.isInteger(maxValue) && maxValue > 0
            ? BigInt(maxValue)
            : 0n
    );

    renderTradeInfo();

    const {value} = readTradeQuantity();

    if (value === null || !tradeState.tradable) {

        tradeElement("trade-dialog").close();

        showMessage(
            "Der Kurs hat sich geändert. Bitte überprüfe " +
            "die Anzahl und bestätige erneut.",
            "warning"
        );

        return;

    }

    renderConfirmation(
        value,
        `Der Kurs hat sich von ${formatCents(oldPrice)} ` +
        `auf ${formatCents(newPrice)} geändert. ` +
        "Es wurde nichts gekauft oder verkauft. " +
        "Bitte bestätige den neuen Kurs erneut."
    );

}


/**
 * Verarbeitet Fehler der Transaktionsanfrage.
 *
 * Test:
 * - PRICE_CHANGED öffnet die erneute Bestätigung.
 * - Unklare Verbindungsfehler sperren die Seite.
 * - INSUFFICIENT_BALANCE lädt die aktuellen Werte neu.
 */
async function handleTradeError(error) {

    const dialog = tradeElement("trade-dialog");

    if (error.errorCode === "PRICE_CHANGED") {

        handlePriceChanged(error.details);

        return;

    }

    const uncertain = [
        "BACKEND_TIMEOUT",
        "BACKEND_UNAVAILABLE",
        "FRONTEND_UNAVAILABLE",
        "COMMUNICATION_ERROR",
        "INVALID_RESPONSE",
        "INVALID_BACKEND_RESPONSE"
    ].includes(error.errorCode) || error.status >= 500;

    if (
        uncertain &&
        error.errorCode !== "STOCK_DATA_UNAVAILABLE"
    ) {

        tradeState.locked = true;

        dialog.close();

        showMessage(
            "Das Ergebnis der Transaktion ist unklar. " +
            "Bitte prüfe Portfolio und Transaktionen, " +
            "bevor du es erneut versuchst.",
            "error"
        );

        updateTradeForm();

        return;

    }

    dialog.close();

    showMessage(error.message, "error");

    const refreshCodes = [
        "INSUFFICIENT_BALANCE",
        "INSUFFICIENT_QUANTITY",
        "TRADE_CONFLICT",
        "STOCK_DATA_UNAVAILABLE"
    ];

    if (refreshCodes.includes(error.errorCode)) {

        await loadTradeInfo();

    }

    if (
        error.errorCode === "STOCK_NOT_FOUND" ||
        error.errorCode === "POSITION_NOT_FOUND"
    ) {

        showTradeUnavailable(error.message);

    }

}


/**
 * Sendet die bestätigte Transaktion genau einmal.
 *
 * Test:
 * - Ein Mehrfachklick erzeugt nur eine Anfrage.
 * - Der Request enthält die bestätigten Werte, aber keine Benutzer-ID.
 * - Ein Fehler wiederholt die Anfrage nicht automatisch.
 */
async function submitTrade() {

    if (tradeState.submitting || tradeState.locked) {

        return;

    }

    const {value} = readTradeQuantity();

    if (
        value === null ||
        !tradeState.tradable ||
        tradeState.price === null
    ) {

        return;

    }

    setTradeBusy(true);

    clearMessage();

    const sell = tradeState.mode === "sell";

    const data = {
        quantity: Number(value),
        confirmed_price: centsToDecimalString(tradeState.price)
    };

    if (sell) {

        data.position_id = Number(tradeState.resourceId);

    } else {

        data.stock_id = Number(tradeState.resourceId);

    }

    try {

        const transaction = await apiRequest(
            `/portfolio/${tradeState.mode}`,
            {method: "POST", data: data}
        );

        tradeElement("trade-dialog").close();

        showTradeResult(transaction);

    } catch (error) {

        await handleTradeError(error);

    } finally {

        setTradeBusy(false);

    }

}


/**
 * Registriert alle Ereignisse und lädt die Seite.
 *
 * Test:
 * - Die Kaufseite verwendet den Modus buy und die Aktien-ID.
 * - Die Verkaufsseite verwendet den Modus sell und die Positions-ID.
 * - Fehlt der Wurzelcontainer, passiert nichts.
 */
function initializeTrade() {

    const root = tradeElement("trade-root");

    if (!root) {

        return;

    }

    tradeState.mode = root.dataset.tradeMode;

    tradeState.resourceId = root.dataset.resourceId;

    const input = tradeElement("trade-quantity");

    input.addEventListener("input", updateTradeForm);

    tradeElement("trade-max-button").addEventListener(
        "click",
        () => {

            input.value = String(tradeState.maxQuantity);

            updateTradeForm();

            input.focus();

        }
    );

    tradeElement("trade-form").addEventListener(
        "submit",
        event => {

            event.preventDefault();

            openTradeConfirmation();

        }
    );

    tradeElement("trade-dialog-confirm").addEventListener(
        "click",
        submitTrade
    );

    tradeElement("trade-dialog-cancel").addEventListener(
        "click",
        () => tradeElement("trade-dialog").close()
    );

    tradeElement("trade-dialog").addEventListener(
        "cancel",
        event => {

            if (tradeState.submitting) {

                event.preventDefault();

            }

        }
    );

    window.addEventListener(
        "pageshow",
        event => {

            if (
                event.persisted &&
                tradeElement("trade-result").hidden
            ) {

                loadTradeInfo();

            }

        }
    );

    tradeElement("trade-price-change-apply").addEventListener(
        "click",
        applyPriceChange
    );

    loadTradeInfo();

    const poller = createPoller(
        async () => {

            await checkTradePrice();

        },
        TRADE_PRICE_INTERVAL
    );

    window.addEventListener("pagehide", () => poller.stop());

    window.addEventListener(
        "pageshow",
        event => {

            if (event.persisted) {

                poller.start();

            }

        }
    );

    // Der erste Abruf erfolgt durch loadTradeInfo(); die Prüfung beginnt
    // nach dem ersten Intervall.
    setTimeout(() => poller.start(), TRADE_PRICE_INTERVAL);

}


document.addEventListener(
    "DOMContentLoaded",
    initializeTrade
);


// End of module
