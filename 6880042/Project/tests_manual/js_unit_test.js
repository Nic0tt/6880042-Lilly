/*
    Modulbeschreibung:
    Einmaliger Test der reinen Hilfsfunktionen von trade.js
    (Cent-Umrechnung ohne Gleitkomma). Aufruf im Ordner Project:
    node tests_manual/js_unit_test.js

    author: Lilly Dürr
    date: 2026-11-27
    version: 1.0.0
    licence: All rights reserved

    KI-Unterstützung: KI-056
*/

"use strict";

const fs = require("fs");
const os = require("os");
const path = require("path");

const js = path.join(__dirname, "..", "Frontend", "static", "js");
const trade = fs.readFileSync(path.join(js, "trade.js"), "utf8")
    .replace(/document\.addEventListener\([\s\S]*?initializeTrade\s*\);/, "");
const formatters = fs.readFileSync(path.join(js, "formatters.js"), "utf8");
const target = path.join(os.tmpdir(), "trade_under_test.js");

fs.writeFileSync(
    target,
    `${formatters}\n${trade}\nmodule.exports = {parseCents, centsToDecimalString, formatCents};`
);

const m = require(target);

/**
 * Vergleicht zwei Werte und gibt das Ergebnis aus.
 *
 * Test:
 * - Gleiche Werte ergeben OK.
 * - Ungleiche Werte ergeben FEHLER und Exit-Code 1.
 */
function eq(actual, expected, name) {

    const ok = actual === expected;

    console.log(ok ? "[OK]" : "[FEHLER]", name, ok ? "" : `${actual} != ${expected}`);

    if (!ok) {

        process.exitCode = 1;

    }

}

eq(m.parseCents("180.00"), 18000n, "J01 180.00");
eq(m.parseCents("45.5"), 4550n, "J02 45.5");
eq(m.parseCents("10.001"), null, "J03 drei Nachkommastellen");
eq(m.parseCents("abc"), null, "J04 abc");
eq(m.parseCents(null), null, "J05 null");
eq(m.parseCents("-5.00"), null, "J06 negativ");
eq(m.centsToDecimalString(5n), "0.05", "J07 5 Cent");
eq(m.centsToDecimalString(18000n), "180.00", "J08 180.00");
eq(
    m.centsToDecimalString(m.parseCents("92233720368547758.07")),
    "92233720368547758.07",
    "J09 Grenzwert exakt"
);
eq(m.formatCents(null), "–", "J10 null ergibt Gedankenstrich");

// End of module
