
"""Modulbeschreibung

    Dieses Modul definiert die einheitlichen
    Fehlermodelle der DividendLife-API.

    author: Lilly Dürr
    date: 2026-11-16
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-044.

from decimal import Decimal

from pydantic import BaseModel


class FieldErrorResponse(BaseModel):
    """Beschreibt einen Fehler eines Eingabefeldes.

    Test:
        - Feldname und Fehlermeldung werden akzeptiert.
        - Ein fehlender Feldname wird abgelehnt.
    """

    field: str
    message: str


class PriceChangedDetails(BaseModel):
    """Enthält aktualisierte Handelsinformationen.

    Test:
        - Alte und neue Kurse werden akzeptiert.
        - Geldbeträge werden als Zeichenketten
          serialisiert.
    """

    confirmed_price: Decimal
    current_price: Decimal
    new_total_amount: Decimal
    max_quantity: int


class ErrorResponse(BaseModel):
    """Definiert die einheitliche API-Fehlerantwort.

    Test:
        - Fehlercode und Meldung werden akzeptiert.
        - Optionale Informationen können fehlen.
        - Details einer Kursänderung werden eingebunden.
    """

    error_code: str
    message: str

    field_errors: list[FieldErrorResponse] | None = None

    details: PriceChangedDetails | None = None


# End of module
