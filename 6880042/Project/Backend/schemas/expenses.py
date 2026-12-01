
"""Modulbeschreibung

    Dieses Modul definiert die Anfrage- und
    Antwortmodelle der Ausgabenverwaltung.

    author: Lilly Dürr
    date: 2026-11-16
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-045.

from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field
)


class ExpenseRequest(BaseModel):
    """Definiert die Eingabedaten einer Ausgabe.

    Test:
        - Eine gültige Bezeichnung und ein
          positiver Betrag werden akzeptiert.
        - Negative Beträge werden abgelehnt.
        - Beträge mit mehr als zwei relevanten
          Nachkommastellen werden abgelehnt.
        - Zusätzliche Attribute werden abgelehnt.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    expense_name: str = Field(
        min_length=1,
        max_length=100
    )

    monthly_amount: Decimal = Field(
        gt=0,
        le=Decimal("92233720368547758.07"),
        max_digits=19,
        decimal_places=2,
        allow_inf_nan=False
    )


class ExpenseResponse(BaseModel):
    """Definiert die Antwort einer einzelnen Ausgabe.

    Test:
        - Eine vollständige Ausgabe wird akzeptiert.
        - Ein SQLAlchemy-Objekt kann in das
          Antwortmodell umgewandelt werden.
        - Der Betrag wird als Zeichenkette
          serialisiert.
    """

    model_config = ConfigDict(
        from_attributes=True
    )

    expense_id: int

    expense_name: str

    monthly_amount: Decimal


class ExpenseOverviewResponse(BaseModel):
    """Definiert die Übersicht monatlicher Ausgaben.

    Test:
        - Mehrere Ausgaben können enthalten sein.
        - Eine leere Ausgabenliste wird akzeptiert.
        - Die Gesamtsumme wird als Decimal
          verarbeitet.
    """

    expenses: list[ExpenseResponse]

    total_monthly_expenses: Decimal


# End of module
