
"""Modulbeschreibung

    Dieses Modul verwaltet die monatlichen Ausgaben
    der Benutzer von DividendLife.

    Es ermöglicht das Hinzufügen, Bearbeiten,
    Löschen und Abrufen von Ausgaben sowie die
    Berechnung der monatlichen Gesamtausgaben.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-032.

from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from Backend.models.expense import Expense
from Backend.models.user import User


class ExpenseService:
    """Verwaltet die monatlichen Ausgaben eines Benutzers."""

    def __init__(self, db: Session) -> None:
        """Initialisiert den ExpenseService.

        Args:
            db (Session): Aktuelle Datenbanksitzung.

        Test:
            - Die übergebene Datenbanksitzung
              wird im Attribut db gespeichert.
            - Zwei Serviceinstanzen können
              unterschiedliche Sitzungen verwenden.
        """
        self.db = db

    def _validate_expense_name(
        self,
        expense_name: str
    ) -> None:
        """Überprüft die Ausgabenbezeichnung.

        Args:
            expense_name (str): Ausgabenbezeichnung.

        Raises:
            TypeError: Bei falschem Datentyp.
            ValueError: Bei ungültiger Bezeichnung.

        Test:
            - Miete ist eine gültige Bezeichnung.
            - Lebensmittel 2 ist eine gültige Bezeichnung.
            - Möbel ist eine gültige Bezeichnung.
            - Eine leere Bezeichnung wird abgelehnt.
            - Eine Bezeichnung mit Sonderzeichen
              wird abgelehnt.
            - Mehr als 100 Zeichen werden abgelehnt.
        """
        if not isinstance(expense_name, str):
            raise TypeError(
                "Die Ausgabenbezeichnung muss "
                "eine Zeichenkette sein."
            )

        expense_name = expense_name.strip()

        if not 1 <= len(expense_name) <= 100:
            raise ValueError(
                "Die Ausgabenbezeichnung muss "
                "zwischen 1 und 100 Zeichen enthalten."
            )

        if not all(
            character.isalpha()
            or character.isdecimal()
            or character == " "
            for character in expense_name
        ):
            raise ValueError(
                "Die Ausgabenbezeichnung darf nur "
                "Buchstaben, Zahlen und Leerzeichen "
                "enthalten."
            )

    def _validate_expense_amount(
        self,
        monthly_amount: Decimal
    ) -> None:
        """Überprüft den monatlichen Ausgabenbetrag.

        Args:
            monthly_amount (Decimal): Monatlicher Betrag.

        Raises:
            TypeError: Bei falschem Datentyp.
            ValueError: Bei ungültigem Betrag.
            OverflowError: Bei zu großem Betrag.

        Test:
            - 500.00 Euro werden akzeptiert.
            - 0.01 Euro werden akzeptiert.
            - 0 Euro werden abgelehnt.
            - Negative Beträge werden abgelehnt.
            - 12.345 Euro werden abgelehnt.
            - NaN und Infinity werden abgelehnt.
        """
        if not isinstance(monthly_amount, Decimal):
            raise TypeError(
                "Der Ausgabenbetrag muss ein "
                "Decimal sein."
            )

        if (
            not monthly_amount.is_finite()
            or monthly_amount <= 0
        ):
            raise ValueError(
                "Der Ausgabenbetrag muss "
                "größer als 0 sein."
            )

        numerator, denominator = (
            monthly_amount.as_integer_ratio()
        )

        amount_cents, remainder = divmod(
            numerator * 100,
            denominator
        )

        if remainder != 0:
            raise ValueError(
                "Der Ausgabenbetrag darf höchstens "
                "zwei Nachkommastellen besitzen."
            )

        if amount_cents > 2**63 - 1:
            raise OverflowError(
                "Der Ausgabenbetrag überschreitet "
                "den speicherbaren Wertebereich."
            )

    def _get_expense(
        self,
        user_id: int,
        expense_id: int
    ) -> Expense:
        """Ruft eine Ausgabe des Benutzers ab.

        Args:
            user_id (int): ID des Benutzers.
            expense_id (int): ID der Ausgabe.

        Returns:
            Expense: Gefundene Ausgabe.

        Raises:
            LookupError: Wenn die Ausgabe nicht
                existiert oder einem anderen
                Benutzer gehört.

        Test:
            - Eine eigene Ausgabe wird zurückgegeben.
            - Eine unbekannte Ausgabe wird abgelehnt.
            - Eine fremde Ausgabe wird abgelehnt.
        """
        statement = select(Expense).where(
            Expense.expense_id == expense_id,
            Expense.user_id == user_id
        )

        expense = self.db.execute(
            statement
        ).scalar_one_or_none()

        if expense is None:
            raise LookupError(
                "Die Ausgabe wurde nicht gefunden."
            )

        return expense

    def _expense_name_exists(
        self,
        user_id: int,
        expense_name: str,
        exclude_expense_id: int | None = None
    ) -> bool:
        """Überprüft, ob eine Bezeichnung bereits existiert.

        Args:
            user_id (int): ID des Benutzers.
            expense_name (str): Ausgabenbezeichnung.
            exclude_expense_id (int | None):
                Auszuschließende Ausgabe beim Bearbeiten.

        Returns:
            bool: True, wenn die Bezeichnung existiert.

        Test:
            - Eine vorhandene Bezeichnung ergibt True.
            - Eine unbekannte Bezeichnung ergibt False.
            - Bezeichnungen anderer Benutzer werden
              nicht berücksichtigt.
            - Die ausgeschlossene Ausgabe wird
              nicht berücksichtigt.
            - Miete und miete gelten als unterschiedliche
              Bezeichnungen.
        """
        statement = select(
            Expense.expense_id
        ).where(
            Expense.user_id == user_id,
            Expense.expense_name == expense_name.strip()
        )

        if exclude_expense_id is not None:
            statement = statement.where(
                Expense.expense_id != exclude_expense_id
            )

        result = self.db.execute(
            statement.limit(1)
        ).scalar_one_or_none()

        return result is not None

    def add_expense(
        self,
        user_id: int,
        expense_name: str,
        monthly_amount: Decimal
    ) -> Expense:
        """Erstellt eine neue monatliche Ausgabe.

        Args:
            user_id (int): ID des Benutzers.
            expense_name (str): Ausgabenbezeichnung.
            monthly_amount (Decimal): Monatlicher Betrag.

        Returns:
            Expense: Neu erstellte Ausgabe.

        Raises:
            LookupError: Bei unbekanntem Benutzer.
            ValueError: Bei ungültigen Eingaben oder
                bereits vorhandener Bezeichnung.

        Test:
            - Miete mit 500 Euro wird gespeichert.
            - Leerzeichen am Anfang und Ende werden entfernt.
            - Eine doppelte Bezeichnung wird abgelehnt.
            - Ein negativer Betrag wird abgelehnt.
            - Ein unbekannter Benutzer wird abgelehnt.
        """
        self._validate_expense_name(expense_name)
        self._validate_expense_amount(monthly_amount)

        expense_name = expense_name.strip()

        self.db.flush()

        if self.db.get(User, user_id) is None:
            raise LookupError(
                "Der Benutzer wurde nicht gefunden."
            )

        if self._expense_name_exists(
            user_id,
            expense_name
        ):
            raise ValueError(
                "Diese Ausgabenbezeichnung "
                "existiert bereits."
            )

        expense = Expense(
            user_id=user_id,
            expense_name=expense_name,
            monthly_amount=monthly_amount
        )

        self.db.add(expense)
        self.db.flush()

        return expense

    def update_expense(
        self,
        user_id: int,
        expense_id: int,
        expense_name: str,
        monthly_amount: Decimal
    ) -> Expense:
        """Bearbeitet eine vorhandene Ausgabe.

        Args:
            user_id (int): ID des Benutzers.
            expense_id (int): ID der Ausgabe.
            expense_name (str): Neue Bezeichnung.
            monthly_amount (Decimal): Neuer Betrag.

        Returns:
            Expense: Aktualisierte Ausgabe.

        Test:
            - Miete wird von 500 auf 550 Euro geändert.
            - Eine Bezeichnung kann geändert werden.
            - Die eigene Bezeichnung darf unverändert
              bleiben.
            - Eine bereits anderweitig verwendete
              Bezeichnung wird abgelehnt.
            - Eine fremde Ausgabe wird nicht verändert.
        """
        expense = self._get_expense(
            user_id,
            expense_id
        )

        self._validate_expense_name(expense_name)
        self._validate_expense_amount(monthly_amount)

        expense_name = expense_name.strip()

        if self._expense_name_exists(
            user_id,
            expense_name,
            expense_id
        ):
            raise ValueError(
                "Diese Ausgabenbezeichnung "
                "existiert bereits."
            )

        expense.expense_name = expense_name
        expense.monthly_amount = monthly_amount

        self.db.flush()

        return expense

    def delete_expense(
        self,
        user_id: int,
        expense_id: int
    ) -> None:
        """Löscht eine monatliche Ausgabe.

        Args:
            user_id (int): ID des Benutzers.
            expense_id (int): ID der Ausgabe.

        Test:
            - Eine eigene Ausgabe wird gelöscht.
            - Eine unbekannte Ausgabe wird abgelehnt.
            - Eine fremde Ausgabe wird nicht gelöscht.
        """
        expense = self._get_expense(
            user_id,
            expense_id
        )

        self.db.delete(expense)
        self.db.flush()

    def get_expenses(
        self,
        user_id: int
    ) -> list[Expense]:
        """Ruft alle Ausgaben des Benutzers ab.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            list[Expense]: Alphabetisch sortierte Ausgaben.

        Test:
            - Mehrere eigene Ausgaben werden zurückgegeben.
            - Ausgaben anderer Benutzer werden ausgeschlossen.
            - Ohne Ausgaben wird eine leere Liste zurückgegeben.
            - Ausgaben werden nach Bezeichnung sortiert.
        """
        statement = (
            select(Expense)
            .where(
                Expense.user_id == user_id
            )
            .order_by(
                Expense.expense_name,
                Expense.expense_id
            )
        )

        return list(
            self.db.scalars(statement).all()
        )

    def calculate_total_monthly_expenses(
        self,
        user_id: int
    ) -> Decimal:
        """Berechnet die monatlichen Gesamtausgaben.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            Decimal: Summe aller monatlichen Ausgaben.

        Test:
            - 500 Euro und 250 Euro ergeben 750 Euro.
            - Ohne Ausgaben werden 0 Euro zurückgegeben.
            - Änderungen werden bei der nächsten
              Berechnung berücksichtigt.
            - Fremde Ausgaben werden nicht addiert.
        """
        expenses = self.get_expenses(user_id)

        total_expenses = sum(
            (
                expense.monthly_amount
                for expense in expenses
            ),
            Decimal("0.00")
        )

        return total_expenses


# End of module
