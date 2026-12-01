
"""Modulbeschreibung

    Dieses Modul definiert die Pydantic-Schemas
    für die Verwaltung persönlicher Benutzerdaten
    und Benutzerkonten.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-039.

from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class UpdateNameRequest(BaseModel):
    """Definiert die Eingabedaten einer Namensänderung.

    Test:
        - Ein neuer vollständiger Name wird akzeptiert.
        - Ein fehlender Name wird abgelehnt.
        - Zusätzliche Attribute wie username
          werden abgelehnt.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    full_name: str = Field(
        min_length=1,
        max_length=200
    )


class ChangePasswordRequest(BaseModel):
    """Definiert die Eingabedaten einer Passwortänderung.

    Test:
        - Drei vollständige Passwortfelder
          werden akzeptiert.
        - Eine fehlende Passwortbestätigung
          wird abgelehnt.
        - Ein leeres neues Passwort wird abgelehnt.
        - Die Passwörter erscheinen nicht in repr().
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    current_password: str = Field(
        min_length=1,
        max_length=72,
        repr=False
    )

    new_password: str = Field(
        min_length=1,
        max_length=72,
        repr=False
    )

    password_confirmation: str = Field(
        min_length=1,
        max_length=72,
        repr=False
    )


class DeleteUserRequest(BaseModel):
    """Definiert die Eingabedaten einer Kontolöschung.

    Test:
        - Ein Passwort wird akzeptiert.
        - Ein fehlendes Passwort wird abgelehnt.
        - Eine zusätzliche Benutzer-ID
          wird abgelehnt.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    password: str = Field(
        min_length=1,
        max_length=72,
        repr=False
    )


class UserResponse(BaseModel):
    """Definiert die öffentlich zurückgegebenen Benutzerdaten.

    Test:
        - Ein SQLAlchemy-User kann in das Schema
          umgewandelt werden.
        - Der Passwort-Hash wird nicht zurückgegeben.
        - Guthaben und Startkapital werden
          nicht zurückgegeben.
        - Das Geburtsdatum wird im ISO-Format
          serialisiert.
    """

    model_config = ConfigDict(
        from_attributes=True
    )

    user_id: int

    full_name: str

    birth_date: date

    username: str


# End of module
