
/*
    Modulbeschreibung:
    Einstellungen: Namensänderung, Passwortänderung,
    Verwaltung der monatlichen Ausgaben und Kontolöschung.
    Die Validierung der Namens- und Passwortregeln nutzt
    die Funktionen aus auth.js; verbindlich prüft das Backend.

    author: Lilly Dürr
    date: 2026-11-27
    version: 1.0.0
    licence: All rights reserved

    KI-Unterstützung: KI-060
*/

"use strict";


let editingExpenseId = null;

let deletingExpense = null;

let expenseList = [];

let settingsBusy = false;


/**
 * Wandelt eine deutsche oder englische Betragseingabe um.
 *
 * Test:
 * - "1.234,56" und "1234.56" ergeben "1234.56".
 * - "12,5" ergibt "12.50".
 * - "0", "-5", "1,234" und "abc" ergeben null.
 */
function parseAmountInput(raw) {

    let text = raw.trim().replace(/\s|€/g, "");

    if (text.includes(",")) {

        text = text.replace(/\./g, "").replace(",", ".");

    } else if (/^\d{1,3}(\.\d{3})+$/.test(text)) {

        text = text.replace(/\./g, "");

    }

    if (!/^\d{1,16}(\.\d{1,2})?$/.test(text)) {

        return null;

    }

    const [euros, cents = ""] = text.split(".");

    const normalized = `${BigInt(euros)}.${cents.padEnd(2, "0")}`;

    return normalized === "0.00" ? null : normalized;

}


/**
 * Zeigt eine Rückmeldung im Bereich der Einstellungen.
 *
 * Test:
 * - Erfolg und Fehler verwenden die globale Meldung.
 * - Die Seite scrollt zur Meldung.
 */
function notify(text, type) {

    showMessage(text, type);

    document
        .getElementById("global-message")
        .scrollIntoView({block: "nearest"});

}


/**
 * Sperrt Formularbuttons während einer Anfrage.
 *
 * Test:
 * - Während der Anfrage sind die Buttons gesperrt.
 * - Danach sind sie wieder aktiv.
 */
function setBusy(busy, ...buttonIds) {

    settingsBusy = busy;

    for (const id of buttonIds) {

        document.getElementById(id).disabled = busy;

    }

}


/**
 * Lädt die persönlichen Daten.
 *
 * Test:
 * - Name, Benutzername und Geburtsdatum werden angezeigt.
 * - Ein Fehler zeigt eine Meldung.
 */
async function loadProfile() {

    try {

        const user = await apiRequest("/users/me");

        document.getElementById("settings-username").value =
            user.username;

        document.getElementById("settings-birth-date").value =
            new Date(`${user.birth_date}T12:00:00Z`)
                .toLocaleDateString("de-DE", {timeZone: "UTC"});

        document.getElementById("full_name").value = user.full_name;

        document.getElementById("name-submit").disabled = false;

    } catch (error) {

        if (error.status !== 401) {

            notify(error.message, "error");

        }

    }

}


/**
 * Speichert den geänderten Namen.
 *
 * Test:
 * - Ein gültiger Name wird gespeichert.
 * - Ein ungültiger Name löst keine Anfrage aus.
 * - Ein Backend-Fehler wird am Feld angezeigt.
 */
async function submitName(event) {

    event.preventDefault();

    if (settingsBusy) {

        return;

    }

    const form = event.currentTarget;

    clearFieldErrors(form);

    clearMessage();

    const input = document.getElementById("full_name");

    const name = input.value.trim();

    if (!isValidFullName(name)) {

        showFieldError(
            "full_name",
            "Bitte gib einen gültigen Namen mit 2 bis 100 Zeichen ein."
        );

        return;

    }

    setBusy(true, "name-submit");

    try {

        const user = await apiRequest(
            "/users/me/name",
            {method: "PUT", data: {full_name: name}}
        );

        input.value = user.full_name;

        notify("Der Name wurde gespeichert.", "success");

    } catch (error) {

        showFieldError("full_name", error.message);

    } finally {

        setBusy(false, "name-submit");

    }

}


/**
 * Ändert das Passwort.
 *
 * Test:
 * - Ungleiche Passwörter lösen keine Anfrage aus.
 * - Bei Erfolg werden alle Passwortfelder geleert.
 * - Ein falsches aktuelles Passwort wird am Feld angezeigt.
 */
async function submitPassword(event) {

    event.preventDefault();

    if (settingsBusy) {

        return;

    }

    const form = event.currentTarget;

    clearFieldErrors(form);

    clearMessage();

    const current = document.getElementById("current_password");

    const next = document.getElementById("new_password");

    const confirmation = document.getElementById("password_confirmation");

    let valid = true;

    if (current.value === "") {

        showFieldError("current_password", "Bitte gib dein aktuelles Passwort ein.");

        valid = false;

    }

    if (!isValidPassword(next.value)) {

        showFieldError(
            "new_password",
            "Das Passwort erfüllt die Anforderungen nicht."
        );

        valid = false;

    }

    if (next.value !== confirmation.value) {

        showFieldError(
            "password_confirmation",
            "Die Passwörter stimmen nicht überein."
        );

        valid = false;

    }

    if (!valid) {

        return;

    }

    setBusy(true, "password-submit");

    try {

        await apiRequest(
            "/users/me/password",
            {
                method: "PUT",
                data: {
                    current_password: current.value,
                    new_password: next.value,
                    password_confirmation: confirmation.value
                }
            }
        );

        form.reset();

        notify("Das Passwort wurde geändert.", "success");

    } catch (error) {

        if (error.status === 403) {

            showFieldError("current_password", error.message);

        } else {

            notify(error.message, "error");

        }

    } finally {

        setBusy(false, "password-submit");

    }

}


/**
 * Erstellt die Zeile einer Ausgabe.
 *
 * Test:
 * - Bezeichnung und Betrag werden als Text dargestellt.
 * - Bearbeiten- und Löschen-Button tragen die Bezeichnung im aria-label.
 */
function createExpenseRow(expense) {

    const edit = el("button", {
        className: "button button-secondary",
        text: "Bearbeiten",
        attrs: {
            type: "button",
            "aria-label": `${expense.expense_name} bearbeiten`
        }
    });

    edit.addEventListener("click", () => openExpenseDialog(expense));

    const remove = el("button", {
        className: "button button-danger",
        text: "Löschen",
        attrs: {
            type: "button",
            "aria-label": `${expense.expense_name} löschen`
        }
    });

    remove.addEventListener("click", () => openExpenseDeleteDialog(expense));

    const actions = document.createElement("td");

    actions.appendChild(
        el("div", {className: "inline-actions"}, edit, remove)
    );

    const row = el("tr");

    row.append(
        cell(expense.expense_name),
        cell(formatCurrency(expense.monthly_amount), {numeric: true}),
        actions
    );

    return row;

}


/**
 * Lädt und zeigt die Ausgaben.
 *
 * Test:
 * - Ausgaben und Summe werden dargestellt.
 * - Eine leere Liste zeigt einen Hinweis.
 * - Ein Fehler zeigt eine Meldung.
 */
async function loadExpenses() {

    const status = document.getElementById("expenses-status");

    try {

        const data = await apiRequest("/expenses");

        expenseList = data.expenses;

        status.hidden = true;

        document
            .getElementById("expenses-body")
            .replaceChildren(...expenseList.map(createExpenseRow));

        document.querySelector("#expenses-total strong").textContent =
            formatCurrency(data.total_monthly_expenses);

        const empty = document.getElementById("expenses-empty");

        empty.hidden = expenseList.length > 0;

        empty.textContent =
            "Du hast noch keine monatlichen Ausgaben hinterlegt.";

    } catch (error) {

        if (error.status === 401) {

            return;

        }

        status.textContent = error.message;

        status.hidden = false;

        document.getElementById("expenses-empty").textContent =
            "Die Ausgaben konnten nicht geladen werden.";

    }

}


/**
 * Öffnet den Dialog zum Hinzufügen oder Bearbeiten.
 *
 * Test:
 * - Ohne Ausgabe sind die Felder leer.
 * - Mit Ausgabe sind Bezeichnung und Betrag vorausgefüllt.
 */
function openExpenseDialog(expense = null) {

    const dialog = document.getElementById("expense-dialog");

    clearFieldErrors(dialog);

    editingExpenseId = expense ? expense.expense_id : null;

    document.getElementById("expense-dialog-title").textContent =
        expense ? "Ausgabe bearbeiten" : "Ausgabe hinzufügen";

    document.getElementById("expense_name").value =
        expense ? expense.expense_name : "";

    document.getElementById("monthly_amount").value = expense
        ? expense.monthly_amount.replace(".", ",")
        : "";

    dialog.showModal();

    document.getElementById("expense_name").focus();

}


/**
 * Speichert eine neue oder geänderte Ausgabe.
 *
 * Test:
 * - Eine gültige Eingabe wird gespeichert und die Liste aktualisiert.
 * - Eine ungültige Eingabe löst keine Anfrage aus.
 * - EXPENSE_NAME_EXISTS wird am Bezeichnungsfeld angezeigt.
 */
async function submitExpense(event) {

    event.preventDefault();

    if (settingsBusy) {

        return;

    }

    const dialog = document.getElementById("expense-dialog");

    clearFieldErrors(dialog);

    const name = document.getElementById("expense_name").value.trim();

    const amount = parseAmountInput(
        document.getElementById("monthly_amount").value
    );

    let valid = true;

    if (name.length < 1 || name.length > 100) {

        showFieldError(
            "expense_name",
            "Bitte gib eine Bezeichnung mit 1 bis 100 Zeichen ein."
        );

        valid = false;

    }

    if (amount === null) {

        showFieldError(
            "monthly_amount",
            "Bitte gib einen positiven Betrag mit höchstens " +
            "zwei Nachkommastellen ein."
        );

        valid = false;

    }

    if (!valid) {

        return;

    }

    const editing = editingExpenseId !== null;

    setBusy(true, "expense-save");

    try {

        await apiRequest(
            editing ? `/expenses/${editingExpenseId}` : "/expenses",
            {
                method: editing ? "PUT" : "POST",
                data: {expense_name: name, monthly_amount: amount}
            }
        );

        dialog.close();

        notify(
            editing ? "Die Ausgabe wurde geändert."
                    : "Die Ausgabe wurde hinzugefügt.",
            "success"
        );

        await loadExpenses();

    } catch (error) {

        showFieldError(
            error.errorCode === "EXPENSE_NAME_EXISTS"
                ? "expense_name"
                : "monthly_amount",
            error.message
        );

    } finally {

        setBusy(false, "expense-save");

    }

}


/**
 * Öffnet die Löschbestätigung einer Ausgabe.
 *
 * Test:
 * - Der Text nennt die Bezeichnung.
 * - Der Dialog öffnet ohne Fehleranzeige.
 */
function openExpenseDeleteDialog(expense) {

    deletingExpense = expense;

    document.getElementById("expense-delete-text").textContent =
        `Möchtest du die Ausgabe „${expense.expense_name}“ ` +
        "wirklich löschen?";

    document.getElementById("expense-delete-error").hidden = true;

    document.getElementById("expense-delete-dialog").showModal();

}


/**
 * Löscht die bestätigte Ausgabe.
 *
 * Test:
 * - Nach Bestätigung wird die Ausgabe gelöscht.
 * - Ein Fehler lässt die Ausgabe bestehen und zeigt eine Meldung.
 */
async function confirmExpenseDelete() {

    if (settingsBusy || deletingExpense === null) {

        return;

    }

    setBusy(true, "expense-delete-confirm");

    try {

        await apiRequest(
            `/expenses/${deletingExpense.expense_id}`,
            {method: "DELETE"}
        );

        document.getElementById("expense-delete-dialog").close();

        notify("Die Ausgabe wurde gelöscht.", "success");

        await loadExpenses();

    } catch (error) {

        const element = document.getElementById("expense-delete-error");

        element.textContent = error.message;

        element.hidden = false;

    } finally {

        setBusy(false, "expense-delete-confirm");

    }

}


/**
 * Löscht das Benutzerkonto nach Passworteingabe.
 *
 * Test:
 * - Ohne Passwort wird keine Anfrage gesendet.
 * - Ein falsches Passwort lässt das Konto bestehen.
 * - Bei Erfolg wird die Sitzung entfernt und /login geöffnet.
 */
async function submitAccountDeletion(event) {

    event.preventDefault();

    if (settingsBusy) {

        return;

    }

    const form = event.currentTarget;

    clearFieldErrors(form);

    const password = document.getElementById("delete_password");

    if (password.value === "") {

        showFieldError(
            "delete_password",
            "Bitte gib dein Passwort zur Bestätigung ein."
        );

        return;

    }

    setBusy(true, "delete-confirm", "delete-cancel");

    try {

        await apiRequest(
            "/users/me",
            {method: "DELETE", data: {password: password.value}}
        );

        password.value = "";

        clearSession();

        window.location.replace("/login");

    } catch (error) {

        showFieldError("delete_password", error.message);

        setBusy(false, "delete-confirm", "delete-cancel");

    }

}


/**
 * Registriert alle Ereignisse und lädt die Daten.
 *
 * Test:
 * - Alle Formulare erhalten einen Submit-Listener.
 * - Profil und Ausgaben werden geladen.
 * - Abbrechen schließt Dialoge ohne Anfrage.
 */
function initializeSettings() {

    document
        .getElementById("name-form")
        .addEventListener("submit", submitName);

    document
        .getElementById("password-form")
        .addEventListener("submit", submitPassword);

    document
        .getElementById("expense-form")
        .addEventListener("submit", submitExpense);

    document
        .getElementById("delete-form")
        .addEventListener("submit", submitAccountDeletion);

    document
        .getElementById("expense-add")
        .addEventListener("click", () => openExpenseDialog());

    document
        .getElementById("expense-cancel")
        .addEventListener(
            "click",
            () => document.getElementById("expense-dialog").close()
        );

    document
        .getElementById("expense-delete-confirm")
        .addEventListener("click", confirmExpenseDelete);

    document
        .getElementById("expense-delete-cancel")
        .addEventListener(
            "click",
            () => document.getElementById("expense-delete-dialog").close()
        );

    document
        .getElementById("delete-open")
        .addEventListener(
            "click",
            () => {

                clearFieldErrors(document.getElementById("delete-form"));

                document.getElementById("delete_password").value = "";

                document.getElementById("delete-dialog").showModal();

            }
        );

    document
        .getElementById("delete-cancel")
        .addEventListener(
            "click",
            () => {

                document.getElementById("delete_password").value = "";

                document.getElementById("delete-dialog").close();

            }
        );

    loadProfile();

    loadExpenses();

}


document.addEventListener("DOMContentLoaded", initializeSettings);


window.addEventListener("pageshow", event => {

    if (event.persisted) {

        document.getElementById("delete_password").value = "";

        loadProfile();

        loadExpenses();

    }

});


// End of module
