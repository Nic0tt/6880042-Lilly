
/*
    Modulbeschreibung:
    Verarbeitung und Validierung der Anmelde-
    und Registrierungsformulare.

    author: Lilly Dürr
    date: 2026-11-16
    version: 1.0.0
    licence: All rights reserved

    KI-Unterstützung: KI-053
*/

"use strict";


/**
 * Zeigt einen Fehler an einem Eingabefeld an.
 *
 * Test:
 * - Der Fehlertext wird sichtbar.
 * - Das Eingabefeld wird als ungültig markiert.
 */
function showFieldError(field, message) {

    const input = document.getElementById(field);

    const element = document.getElementById(
        `${field}-error`
    );

    if (!input || !element) {

        return;

    }

    input.setAttribute("aria-invalid", "true");

    element.textContent = message;

    element.hidden = false;

}


/**
 * Entfernt alle bisherigen Formularfehler.
 *
 * Test:
 * - Fehlertexte werden ausgeblendet.
 * - Ungültigkeitsmarkierungen werden entfernt.
 */
function clearFieldErrors(form) {

    form.querySelectorAll(".field-error").forEach(
        element => {

            element.hidden = true;

            element.textContent = "";

        }
    );

    form.querySelectorAll("[aria-invalid]").forEach(
        element => {

            element.removeAttribute("aria-invalid");

        }
    );

}


/**
 * Ermittelt das aktuelle Datum in Europe/Berlin.
 *
 * Test:
 * - Das Datum besitzt das Format YYYY-MM-DD.
 * - Die Zeitzone Europe/Berlin wird berücksichtigt.
 */
function getTodayDate() {

    const parts = new Intl.DateTimeFormat("de-DE", {
        timeZone: "Europe/Berlin",
        year: "numeric",
        month: "2-digit",
        day: "2-digit"
    }).formatToParts(new Date());

    const values = Object.fromEntries(
        parts.map(
            part => [part.type, part.value]
        )
    );

    return `${values.year}-${values.month}-${values.day}`;

}


/**
 * Überprüft den Benutzernamen.
 *
 * Test:
 * - Anna123 wird akzeptiert.
 * - Benutzernamen mit Leerzeichen werden abgelehnt.
 * - Benutzernamen unter drei Zeichen werden abgelehnt.
 */
function isValidUsername(username) {

    return /^[A-Za-z0-9_-]{3,30}$/.test(username);

}


/**
 * Überprüft den vollständigen Namen.
 *
 * Test:
 * - Anna Müller wird akzeptiert.
 * - Namen mit Bindestrichen werden akzeptiert.
 * - Namen mit Zahlen werden abgelehnt.
 */
function isValidFullName(name) {

    return (
        [...name].length >= 2 &&
        [...name].length <= 100 &&
        /^[\p{L} '\u2019-]+$/u.test(name) &&
        /\p{L}/u.test(name)
    );

}


/**
 * Überprüft ein neues Passwort.
 *
 * Test:
 * - Test123! wird akzeptiert.
 * - Ein Passwort ohne Sonderzeichen wird abgelehnt.
 * - Passwörter über 72 UTF-8-Bytes werden abgelehnt.
 */
function isValidPassword(password) {

    return (
        [...password].length >= 8 &&
        new TextEncoder().encode(password).length <= 72 &&
        /\p{Lu}/u.test(password) &&
        /\p{Ll}/u.test(password) &&
        /\p{Nd}/u.test(password) &&
        /[^\p{L}\p{N}\p{Z}\p{C}\s]/u.test(password) &&
        !/[\p{C}\p{Zl}\p{Zp}]/u.test(password)
    );

}


/**
 * Überprüft ein Geburtsdatum.
 *
 * Test:
 * - Ein gültiges vergangenes Datum wird akzeptiert.
 * - Ein zukünftiges Datum wird abgelehnt.
 * - Ein ungültiger Kalendertag wird abgelehnt.
 */
function isValidBirthDate(value) {

    if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) {

        return false;

    }

    const date = new Date(
        `${value}T00:00:00Z`
    );

    return (
        Number.isFinite(date.getTime()) &&
        date.toISOString().slice(0, 10) === value &&
        value >= "0001-01-01" &&
        value <= getTodayDate()
    );

}


/**
 * Überprüft die Anmeldedaten.
 *
 * Test:
 * - Ein gültiger Benutzername wird akzeptiert.
 * - Ein leeres Passwort wird abgelehnt.
 */
function validateLogin(data) {

    const errors = {};

    if (!isValidUsername(data.username)) {

        errors.username = "Bitte gib einen gültigen Benutzernamen ein.";

    }

    if (
        !data.password ||
        new TextEncoder().encode(data.password).length > 72
    ) {

        errors.password = "Bitte gib dein Passwort ein.";

    }

    return errors;

}


/**
 * Überprüft sämtliche Registrierungsdaten.
 *
 * Test:
 * - Vollständig gültige Eingaben erzeugen keine Fehler.
 * - Ein zukünftiges Geburtsdatum wird abgelehnt.
 * - Unterschiedliche Passwörter werden abgelehnt.
 */
function validateRegistration(data) {

    const errors = {};

    if (!isValidFullName(data.full_name)) {

        errors.full_name = "Bitte gib einen gültigen Namen ein.";

    }

    if (!isValidBirthDate(data.birth_date)) {

        errors.birth_date = "Bitte gib ein gültiges Geburtsdatum ein.";

    }

    if (!isValidUsername(data.username)) {

        errors.username = "Der Benutzername muss 3 bis 30 erlaubte Zeichen enthalten.";

    }

    if (!isValidPassword(data.password)) {

        errors.password = "Das Passwort erfüllt nicht alle Anforderungen.";

    }

    if (
        !data.password_confirmation ||
        data.password !== data.password_confirmation
    ) {

        errors.password_confirmation = "Die Passwörter stimmen nicht überein.";

    }

    return errors;

}


/**
 * Zeigt die vom Backend gelieferten Fehler an.
 *
 * Test:
 * - USERNAME_EXISTS markiert den Benutzernamen.
 * - Feldbezogene Fehler werden am Eingabefeld angezeigt.
 */
function displayAuthError(error) {

    if (error.errorCode === "USERNAME_EXISTS") {

        showFieldError(
            "username",
            error.message
        );

    }

    if (Array.isArray(error.fieldErrors)) {

        error.fieldErrors.forEach(
            fieldError => {

                showFieldError(
                    fieldError.field,
                    fieldError.message
                );

            }
        );

    }

    showMessage(
        error.message ||
        "Die Anfrage konnte nicht verarbeitet werden."
    );

}


/**
 * Verarbeitet eine Anmeldung oder Registrierung.
 *
 * Test:
 * - Ungültige Eingaben lösen keine Backend-Anfrage aus.
 * - Eine erfolgreiche Anfrage speichert die Sitzung.
 * - Während der Anfrage bleibt der Button deaktiviert.
 * - Bei einem Fehler wird das Formular wieder freigegeben.
 */
async function submitAuthForm(event) {

    event.preventDefault();

    const form = event.currentTarget;

    const button = form.querySelector(
        'button[type="submit"]'
    );

    if (button.disabled) {

        return;

    }

    clearMessage();

    clearFieldErrors(form);

    const data = Object.fromEntries(
        new FormData(form)
    );

    data.username = data.username.trim();

    const isRegistration = (
        form.id === "register-form"
    );

    if (isRegistration) {

        data.full_name = data.full_name.trim();

    }

    const errors = isRegistration
        ? validateRegistration(data)
        : validateLogin(data);

    if (Object.keys(errors).length > 0) {

        Object.entries(errors).forEach(
            ([field, message]) => {

                showFieldError(field, message);

            }
        );

        showMessage(
            "Bitte überprüfe deine Eingaben."
        );

        return;

    }

    button.disabled = true;

    const originalText = button.textContent;

    button.textContent = "Bitte warten ...";

    let successful = false;

    try {

        const endpoint = isRegistration
            ? "/auth/register"
            : "/auth/login";

        const result = await apiRequest(endpoint, {
            method: "POST",
            data: data,
            authenticated: false
        });

        saveSession(result);

        form.reset();

        successful = true;

        window.location.replace("/dashboard");

    } catch (error) {

        displayAuthError(error);

    } finally {

        if (!successful) {

            button.disabled = false;

            button.textContent = originalText;

        }

    }

}


/**
 * Initialisiert die Anmelde- und Registrierungsformulare.
 *
 * Test:
 * - Das vorhandene Formular erhält einen Submit-Listener.
 * - Das Geburtsdatum erhält eine maximale Datumsvorgabe.
 * - Ohne Formular wird keine Aktion ausgeführt.
 */
function initializeAuthForms() {

    const form = document.querySelector(
        "#login-form, #register-form"
    );

    if (!form) {

        return;

    }

    const birthDate = document.getElementById(
        "birth_date"
    );

    if (birthDate) {

        birthDate.max = getTodayDate();

    }

    form.addEventListener(
        "submit",
        submitAuthForm
    );

    form.querySelector(
        'button[type="submit"]'
    ).disabled = false;

}


document.addEventListener(
    "DOMContentLoaded",
    initializeAuthForms
);


// End of module
