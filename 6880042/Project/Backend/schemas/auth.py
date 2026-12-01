
"""Modulbeschreibung

    Dieses Modul definiert die Pydantic-Schemas
    für die Registrierung und Anmeldung sowie
    die Rückgabe von JWT-Tokens.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-039.

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class RegisterRequest(BaseModel):
    """Definiert die Eingabedaten der Registrierung.

    Test:
        - Vollständige Registrierungsdaten werden
          akzeptiert.
        - Fehlende Pflichtfelder werden abgelehnt.
        - Ein ungültiges Geburtsdatum wird abgelehnt.
        - Ein zusätzliches Attribut user_id
          wird abgelehnt.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    full_name: str = Field(
        min_length=1,
        max_length=200
    )

    birth_date: date

    username: str = Field(
        min_length=1,
        max_length=100
    )

    password: str = Field(
        min_length=1,
        max_length=72,
        repr=False
    )

    password_confirmation: str = Field(
        min_length=1,
        max_length=72,
        repr=False
    )


class LoginRequest(BaseModel):
    """Definiert die Eingabedaten der Anmeldung.

    Test:
        - Benutzername und Passwort werden akzeptiert.
        - Ein fehlendes Passwort wird abgelehnt.
        - Ein leerer Benutzername wird abgelehnt.
        - Das Passwort erscheint nicht in repr().
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    username: str = Field(
        min_length=1,
        max_length=100
    )

    password: str = Field(
        min_length=1,
        max_length=72,
        repr=False
    )


class TokenResponse(BaseModel):
    """Definiert die Antwort der Authentifizierung.

    Test:
        - Ein Token mit Ablaufzeitpunkt wird akzeptiert.
        - Der Standardwert von token_type ist bearer.
        - Ein anderer Token-Typ wird abgelehnt.
        - Der Ablaufzeitpunkt wird als ISO-8601
          serialisiert.
    """

    access_token: str = Field(
        min_length=1,
        repr=False
    )

    token_type: Literal["bearer"] = "bearer"

    expires_at: datetime


# End of module
