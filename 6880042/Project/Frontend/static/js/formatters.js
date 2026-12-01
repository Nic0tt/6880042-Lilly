
/*
    Modulbeschreibung:
    Gemeinsame Formatierung von Geldbeträgen,
    Prozentwerten und Datumsangaben.

    author: Lilly Dürr
    date: 2026-11-17
    version: 1.0.0
    licence: All rights reserved

    KI-Unterstützung: KI-054
*/

"use strict";


const currencyFormatter = new Intl.NumberFormat(
    "de-DE",
    {
        style: "currency",
        currency: "EUR",
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    }
);


const numberFormatter = new Intl.NumberFormat(
    "de-DE",
    {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    }
);


const dateTimeFormatter = new Intl.DateTimeFormat(
    "de-DE",
    {
        timeZone: "Europe/Berlin",
        dateStyle: "medium",
        timeStyle: "medium"
    }
);


/**
 * Wandelt einen numerischen API-Wert in eine Zahl um.
 *
 * Test:
 * - "13000.00" ergibt 13000.
 * - null ergibt null.
 * - Ungueltige Zeichenketten ergeben null.
 * - "0.00" ergibt 0.
 */
function toNumber(value) {

    if (
        typeof value !== "number" &&
        typeof value !== "string"
    ) {

        return null;

    }

    if (
        typeof value === "string" &&
        !/^-?\d+(\.\d+)?$/.test(value)
    ) {

        return null;

    }

    const number = Number(value);

    return Number.isFinite(number)
        ? number
        : null;

}


/**
 * Formatiert einen Geldbetrag in Euro.
 *
 * Test:
 * - 13000 ergibt 13.000,00 Euro.
 * - null ergibt einen Gedankenstrich.
 * - Positive Werte koennen ein Pluszeichen erhalten.
 */
function formatCurrency(value, showSign = false) {

    const number = toNumber(value);

    if (number === null) {

        return "–";

    }

    const prefix = showSign && number > 0
        ? "+"
        : "";

    return prefix + currencyFormatter.format(number);

}


/**
 * Formatiert einen bereits berechneten Prozentwert.
 *
 * Test:
 * - 12.5 ergibt 12,50 %.
 * - 0 ergibt 0,00 %.
 * - null ergibt einen Gedankenstrich.
 * - Negative Werte behalten ihr Minuszeichen.
 */
function formatPercentage(value, showSign = false) {

    const number = toNumber(value);

    if (number === null) {

        return "–";

    }

    const prefix = showSign && number > 0
        ? "+"
        : "";

    return prefix + numberFormatter.format(number) + " %";

}


/**
 * Formatiert einen Zeitpunkt in deutscher Darstellung.
 *
 * Test:
 * - Ein UTC-Zeitpunkt wird in Europe/Berlin dargestellt.
 * - Ein ungueltiger Zeitpunkt ergibt einen Gedankenstrich.
 */
function formatDateTime(value) {

    if (
        typeof value !== "string" ||
        !value.trim()
    ) {

        return "–";

    }

    const date = new Date(value);

    if (!Number.isFinite(date.getTime())) {

        return "–";

    }

    return dateTimeFormatter.format(date);

}


/**
 * Ermittelt die CSS-Klasse eines finanziellen Werts.
 *
 * Test:
 * - 250 ergibt positive.
 * - -250 ergibt negative.
 * - 0 und null ergeben neutral.
 */
function getValueClass(value) {

    const number = toNumber(value);

    if (number === null || number === 0) {

        return "neutral";

    }

    return number > 0
        ? "positive"
        : "negative";

}


// End of module
