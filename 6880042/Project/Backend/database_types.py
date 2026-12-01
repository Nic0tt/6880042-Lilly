
""" Modulbeschreibung

    Definiert benutzerdefinierte Datenbanktypen für die
    Anwendung DividendLife. Geldbeträge werden in Python
    als Decimal verarbeitet und in SQLite als ganzzahlige
    Centbeträge gespeichert.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung: Implementierungsvorschlag
# Siehe KI-Log: KI-005.

from decimal import Decimal

from sqlalchemy import Integer
from sqlalchemy.types import TypeDecorator
from sqlalchemy.engine.interfaces import Dialect


class MoneyType(TypeDecorator):
    """Konvertiert Geldbeträge zwischen Decimal und Integer.

    In Python werden Geldbeträge in Euro verarbeitet.
    In der Datenbank werden sie in Cent gespeichert.
    """

    impl = Integer
    cache_ok = True

    def process_bind_param(
        self,
        value: Decimal | None,
        dialect: Dialect
    ) -> int | None:
        """Konvertiert einen Eurobetrag in einen Centbetrag.

        Args:
            value (Decimal | None): Geldbetrag in Euro.
            dialect (Dialect): Verwendeter Datenbankdialekt.

        Returns:
            int | None: Geldbetrag in Cent oder None.

        Raises:
            TypeError: Wenn der Wert kein Decimal ist.
            ValueError: Wenn der Betrag ungültig ist oder
                nicht als ganzer Centbetrag darstellbar ist.
            OverflowError: Wenn der Betrag den Wertebereich
                eines SQLite-Integer überschreitet.

        Test:
            - Decimal("125.50") ergibt 12550.
            - Decimal("0.99") ergibt 99.
            - None ergibt None.
            - Decimal("12.345") löst einen ValueError aus.
            - Decimal("NaN") löst einen ValueError aus.
        """
        if value is None:
            return None

        if not isinstance(value, Decimal):
            raise TypeError("Geldbeträge müssen Decimal sein.")

        if not value.is_finite():
            raise ValueError("Ungültiger Geldbetrag.")

        numerator, denominator = value.as_integer_ratio()
        cents, remainder = divmod(numerator * 100, denominator)

        if remainder != 0:
            raise ValueError(
                "Geldbeträge müssen in ganzen Cent darstellbar sein."
            )

        if not -(2**63) <= cents <= 2**63 - 1:
            raise OverflowError(
                "Geldbetrag überschreitet den SQLite-Wertebereich."
            )

        return cents

    def process_result_value(
        self,
        value: int | None,
        dialect: Dialect
    ) -> Decimal | None:
        """Konvertiert einen Centbetrag in einen Eurobetrag.

        Args:
            value (int | None): Geldbetrag in Cent.
            dialect (Dialect): Verwendeter Datenbankdialekt.

        Returns:
            Decimal | None: Geldbetrag in Euro oder None.

        Test:
            - 12550 ergibt Decimal("125.50").
            - 99 ergibt Decimal("0.99").
            - 0 ergibt Decimal("0.00").
            - None ergibt None.
        """
        if value is None:
            return None

        return Decimal(value).scaleb(-2)


# End of module
