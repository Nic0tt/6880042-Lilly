# Sequenzdiagramm: Passwortänderung und Kontolöschung

<!-- date: 2026-11-27 -->

```mermaid
sequenceDiagram
    actor U as Benutzer
    participant S as settings.js
    participant B as Backend

    U->>S: Passwortformular absenden
    S->>S: Regeln und Übereinstimmung prüfen (auth.js)
    S->>B: PUT /users/me/password
    alt aktuelles Passwort falsch
        B-->>S: 403, Fehler am Feld "aktuelles Passwort"
    else gültig
        B->>B: andere Sitzungen beenden, aktuelle bleibt
        B-->>S: 204, Felder werden geleert
    end

    U->>S: "Konto löschen", Passwort eingeben
    S->>B: DELETE /users/me (password)
    alt Passwort falsch
        B-->>S: 403, Konto bleibt bestehen
    else richtig
        B->>B: Benutzerdaten löschen, Aktien und Kurshistorie bleiben
        B-->>S: 204
        S->>S: Sitzung entfernen, Weiterleitung /login
    end
```
