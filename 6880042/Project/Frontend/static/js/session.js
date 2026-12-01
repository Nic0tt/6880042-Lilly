
/*
    Modulbeschreibung:
    Verwaltung der clientseitigen Benutzersitzung
    von DividendLife.

    author: Lilly Dürr
    date: 2026-11-16
    version: 1.0.0
    licence: All rights reserved

    KI-Unterstützung: KI-053
*/

"use strict";


const SESSION_TOKEN_KEY = "dividendlife_access_token";

const SESSION_EXPIRY_KEY = "dividendlife_expires_at";

let sessionExpiryTimer = null;


/**
 * Speichert einen Token und dessen Ablaufzeit.
 *
 * Test:
 * - Ein gültiger Token wird gespeichert.
 * - Eine ungültige Ablaufzeit wird abgelehnt.
 * - Eine bereits abgelaufene Sitzung wird abgelehnt.
 */
function saveSession(data) {

    if (
        !data ||
        typeof data.access_token !== "string" ||
        !data.access_token.trim() ||
        data.token_type !== "bearer" ||
        typeof data.expires_at !== "string" ||
        !Number.isFinite(Date.parse(data.expires_at)) ||
        Date.parse(data.expires_at) <= Date.now()
    ) {

        throw new FrontendAPIError(502, {
            error_code: "INVALID_RESPONSE",
            message: "Die Benutzersitzung konnte nicht erstellt werden."
        });

    }

    clearSession();

    try {

        sessionStorage.setItem(
            SESSION_TOKEN_KEY,
            data.access_token
        );

        sessionStorage.setItem(
            SESSION_EXPIRY_KEY,
            data.expires_at
        );

    } catch (error) {

        clearSession();

        throw error;

    }

}


/**
 * Entfernt die gespeicherte Sitzung.
 *
 * Test:
 * - Der JWT-Token wird entfernt.
 * - Die Ablaufzeit und der Timer werden entfernt.
 */
function clearSession() {

    sessionStorage.removeItem(
        SESSION_TOKEN_KEY
    );

    sessionStorage.removeItem(
        SESSION_EXPIRY_KEY
    );

    if (sessionExpiryTimer !== null) {

        clearTimeout(sessionExpiryTimer);

        sessionExpiryTimer = null;

    }

}


/**
 * Gibt den aktuell gespeicherten Token zurück.
 *
 * Test:
 * - Ein gültiger gespeicherter Token wird zurückgegeben.
 * - Ein fehlender Token liefert null.
 * - Eine abgelaufene Sitzung wird entfernt.
 */
function getSessionToken() {

    const token = sessionStorage.getItem(
        SESSION_TOKEN_KEY
    );

    const expiry = sessionStorage.getItem(
        SESSION_EXPIRY_KEY
    );

    if (
        !token ||
        !expiry ||
        !Number.isFinite(Date.parse(expiry)) ||
        Date.parse(expiry) <= Date.now()
    ) {

        clearSession();

        return null;

    }

    return token;

}


/**
 * Beendet die lokale Sitzung und öffnet die Anmeldung.
 *
 * Test:
 * - Der gespeicherte Token wird entfernt.
 * - Das Weiterleitungsziel lautet /login.
 */
function redirectToLogin() {

    clearSession();

    window.location.replace("/login");

}


/**
 * Plant die automatische Beendigung der Sitzung.
 *
 * Test:
 * - Eine gültige Ablaufzeit erzeugt einen Timer.
 * - Eine abgelaufene Sitzung führt zur Anmeldung.
 */
function scheduleSessionExpiry() {

    if (!getSessionToken()) {

        redirectToLogin();

        return;

    }

    const expiry = sessionStorage.getItem(
        SESSION_EXPIRY_KEY
    );

    const remainingTime = (
        Date.parse(expiry) - Date.now()
    );

    if (sessionExpiryTimer !== null) {

        clearTimeout(sessionExpiryTimer);

    }

    sessionExpiryTimer = setTimeout(
        redirectToLogin,
        Math.max(0, remainingTime)
    );

}


/**
 * Meldet den Benutzer nach einer Bestätigung ab.
 *
 * Test:
 * - Abbrechen lässt die Sitzung unverändert.
 * - Eine erfolgreiche Abmeldung entfernt den Token.
 * - Bei einem Verbindungsfehler bleibt die Sitzung
 *   für einen erneuten Abmeldeversuch erhalten.
 * - Während der Abmeldung erscheint der Hinweis, dass der
 *   Abmeldevorgang läuft.
 * - Nach einem Fehler ersetzt die Fehlermeldung den Hinweis.
 */
async function logout() {

    const confirmed = window.confirm(
        "Möchtest du dich wirklich abmelden?"
    );

    if (!confirmed) {

        return;

    }

    const button = document.getElementById(
        "logout-button"
    );

    button.disabled = true;

    showMessage(
        "Du wirst abgemeldet. Der Spielstand wird gespeichert ...",
        "warning"
    );

    try {

        await apiRequest("/auth/logout", {
            method: "POST"
        });

        redirectToLogin();

    } catch (error) {

        showMessage(error.message);

    } finally {

        button.disabled = false;

    }

}


/**
 * Initialisiert die Sitzung beim Öffnen einer Seite.
 *
 * Test:
 * - Öffentliche Seiten sind ohne Token erreichbar.
 * - Geschützte Seiten ohne Token öffnen die Anmeldung.
 * - Gültige Sitzungen aktivieren den Abmeldebutton.
 */
function initializeSession() {

    const requiresAuth = (
        document.body.dataset.requiresAuth === "true"
    );

    if (!requiresAuth) {

        return;

    }

    if (!getSessionToken()) {

        redirectToLogin();

        return;

    }

    scheduleSessionExpiry();

    const button = document.getElementById(
        "logout-button"
    );

    if (button) {

        button.disabled = false;

        button.addEventListener(
            "click",
            logout
        );

    }

}


/**
 * Überprüft die Sitzung nach einer Seitenwiederherstellung.
 *
 * Test:
 * - Eine wiederhergestellte geschützte Seite ohne
 *   Token führt zur Anmeldung.
 * - Eine gültige Sitzung bleibt bestehen.
 */
function checkRestoredSession() {

    if (
        document.body.dataset.requiresAuth === "true" &&
        !getSessionToken()
    ) {

        redirectToLogin();

    }

}


document.addEventListener(
    "DOMContentLoaded",
    initializeSession
);

window.addEventListener(
    "pageshow",
    checkRestoredSession
);


// End of module
