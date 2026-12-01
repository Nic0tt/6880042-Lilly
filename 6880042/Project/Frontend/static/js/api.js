
/*
    Modulbeschreibung:
    Gemeinsame Kommunikation zwischen Browser
    und Python-Frontend.

    author: Lilly Dürr
    date: 2026-11-16
    version: 1.0.0
    licence: All rights reserved

    KI-Unterstützung: KI-053
*/

"use strict";


class FrontendAPIError extends Error {

    /**
     * Speichert Informationen einer fehlgeschlagenen Anfrage.
     *
     * Test:
     * - Statuscode und Fehlercode bleiben erhalten.
     * - Feldfehler und zusätzliche Details bleiben erhalten.
     */
    constructor(status, data = {}) {

        super(
            data.message ||
            "Die Anfrage konnte nicht verarbeitet werden."
        );

        this.name = "FrontendAPIError";

        this.status = status;

        this.errorCode = data.error_code || "UNKNOWN_ERROR";

        this.fieldErrors = data.field_errors || [];

        this.details = data.details || null;

    }

}


/**
 * Sendet eine Anfrage an eine Frontend-Datenroute.
 *
 * Test:
 * - Geschützte Anfragen enthalten den Bearer-Token.
 * - Öffentliche Anfragen enthalten keinen Token.
 * - HTTP 204 liefert null.
 * - HTTP 401 beendet eine ungültige Sitzung.
 * - Verbindungsfehler werden verständlich behandelt.
 */
async function apiRequest(
    endpoint,
    {
        method = "GET",
        data = undefined,
        authenticated = true
    } = {}
) {

    if (
        typeof endpoint !== "string" ||
        !endpoint.startsWith("/") ||
        endpoint.startsWith("//") ||
        endpoint.includes("\\") ||
        endpoint.includes("#") ||
        endpoint.split("?")[0].split("/").some(
            part => part === "." || part === ".."
        )
    ) {

        throw new FrontendAPIError(400, {
            error_code: "INVALID_REQUEST",
            message: "Ungültiger Endpunkt."
        });

    }

    const headers = {
        "Accept": "application/json"
    };

    if (authenticated) {

        const token = getSessionToken();

        if (!token) {

            redirectToLogin();

            throw new FrontendAPIError(401, {
                error_code: "INVALID_TOKEN",
                message: "Eine Anmeldung ist erforderlich."
            });

        }

        headers.Authorization = `Bearer ${token}`;

    }

    const options = {
        method: method,
        headers: headers,
        cache: "no-store",
        redirect: "error"
    };

    if (data !== undefined) {

        headers["Content-Type"] = "application/json";

        options.body = JSON.stringify(data);

    }

    let response;

    try {

        response = await fetch(
            `/data${endpoint}`,
            options
        );

    } catch (error) {

        throw new FrontendAPIError(503, {
            error_code: "FRONTEND_UNAVAILABLE",
            message: "Die Anwendung ist momentan nicht erreichbar."
        });

    }

    if (response.status === 401 && authenticated) {

        redirectToLogin();

    }

    if (response.status === 204) {

        return null;

    }

    let result;

    try {

        result = await response.json();

    } catch (error) {

        throw new FrontendAPIError(502, {
            error_code: "INVALID_RESPONSE",
            message: "Die Anwendung hat eine ungültige Antwort geliefert."
        });

    }

    if (
        result === null ||
        typeof result !== "object"
    ) {

        throw new FrontendAPIError(502, {
            error_code: "INVALID_RESPONSE",
            message: "Ungültiges Antwortformat."
        });

    }

    if (!response.ok) {

        throw new FrontendAPIError(
            response.status,
            result
        );

    }

    return result;

}


/**
 * Zeigt eine globale Rückmeldung an.
 *
 * Test:
 * - Eine Fehlermeldung wird sichtbar.
 * - Eine Erfolgsmeldung erhält die passende CSS-Klasse.
 * - HTML-Zeichen werden als Text dargestellt.
 */
function showMessage(message, type = "error") {

    const element = document.getElementById(
        "global-message"
    );

    if (!element) {

        return;

    }

    const allowedTypes = [
        "error",
        "success",
        "warning"
    ];

    if (!allowedTypes.includes(type)) {

        type = "error";

    }

    element.className = `message message-${type}`;

    element.textContent = message;

    element.hidden = false;

}


/**
 * Entfernt eine globale Rückmeldung.
 *
 * Test:
 * - Eine sichtbare Meldung wird ausgeblendet.
 * - Der vorherige Meldungstext wird entfernt.
 */
function clearMessage() {

    const element = document.getElementById(
        "global-message"
    );

    if (element) {

        element.hidden = true;

        element.textContent = "";

    }

}


// End of module
