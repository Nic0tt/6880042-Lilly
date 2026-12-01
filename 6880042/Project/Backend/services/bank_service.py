
""" Modulbeschreibung

    Verwaltet das virtuelle Guthaben der Benutzer
    der Anwendung DividendLife. Ermöglicht die
    Initialisierung, Abfrage, Überprüfung sowie
    Abbuchung und Gutschrift von Geldbeträgen.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-017.

from decimal import Decimal

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from Backend.config import CONFIG
from Backend.models.user import User



class BankService:
    """Verwaltet das virtuelle Guthaben eines Benutzers.

    Attributes:
        db (Session): Aktuelle Datenbanksitzung.
        initial_capital (Decimal): Startkapital eines
            neu registrierten Benutzers.
    """

    def __init__(self, db: Session) -> None:
        """Initialisiert den BankService.

        Args:
            db (Session): Aktuelle Datenbanksitzung.

        Returns:
            None

        Test:
            - Die übergebene Datenbanksitzung wird
              im Attribut db gespeichert.
            - Bei initial_capital = 13000 in der
              Konfiguration wird das Startkapital
              als Decimal("13000") übernommen.
        """
        self.db = db
        self.initial_capital = Decimal(
            str(CONFIG["initial_capital"])
        )
        self._validate_amount(self.initial_capital)

    def initialize_balance(self, user_id: int) -> None:
        """Überprüft das Startguthaben eines neuen Benutzers.

        Der Benutzer muss bereits mit dem konfigurierten
        Startkapital angelegt worden sein. Ein bestehendes
        Guthaben wird nicht zurückgesetzt.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            None

        Raises:
            ValueError: Wenn das Startkapital oder
                Guthaben nicht dem Startwert entspricht.
            LookupError: Wenn der Benutzer nicht existiert.

        Test:
            - Ein neuer Benutzer mit 13000 Euro
              Startkapital und Guthaben wird akzeptiert.
            - Ein Benutzer mit 11500 Euro Guthaben
              wird abgelehnt. Sein Guthaben bleibt
              unverändert.
        """
        user = self._get_user(user_id)

        if (
            user.starting_capital != self.initial_capital
            or user.cash_balance != self.initial_capital
        ):
            raise ValueError(
                "Das Startguthaben ist nicht korrekt."
            )


    def get_balance(
        self,
        user_id: int
    ) -> Decimal:
        """Ruft das aktuelle Guthaben des Benutzers ab.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            Decimal: Aktuelles Guthaben aus der Datenbank.

        Raises:
            LookupError: Wenn der Benutzer nicht existiert.

        Test:
            - Ein neuer Benutzer besitzt 13000 Euro.
            - Nach einer Abbuchung von 200 Euro
              beträgt das Guthaben 12800 Euro.
            - Nach einem Rollback wird wieder
              das ursprüngliche Guthaben zurückgegeben.
            - Eine unbekannte Benutzer-ID wird abgelehnt.
        """
        self.db.flush()

        statement = select(
            User.cash_balance
        ).where(
            User.user_id == user_id
        )

        balance = self.db.execute(
            statement
        ).scalar_one_or_none()

        if balance is None:
            raise LookupError(
                "Der Benutzer wurde nicht gefunden."
            )

        return balance


    def has_sufficient_balance(
        self,
        user_id: int,
        amount: Decimal
    ) -> bool:
        """Überprüft, ob das Guthaben ausreicht.

        Args:
            user_id (int): ID des Benutzers.
            amount (Decimal): Benötigter Geldbetrag.

        Returns:
            bool: True bei ausreichendem Guthaben,
                andernfalls False.

        Test:
            - Bei 13000 Euro Guthaben und einem
              Betrag von 1500 Euro wird True geliefert.
            - Bei 13000 Euro Guthaben und einem
              Betrag von 14000 Euro wird False geliefert.
            - Bei einem Betrag von genau 13000 Euro
              wird True geliefert.
        """
        self._validate_amount(amount)

        return self.get_balance(user_id) >= amount


    def debit_balance(
        self,
        user_id: int,
        amount: Decimal
    ) -> None:
        """Bucht einen Betrag vom Guthaben ab.

        Args:
            user_id (int): ID des Benutzers.
            amount (Decimal): Abzubuchender Betrag.

        Raises:
            ValueError: Bei ungültigem Betrag
                oder unzureichendem Guthaben.
            LookupError: Wenn der Benutzer nicht existiert.

        Test:
            - 1000 Euro Guthaben minus 200 Euro
              ergeben 800 Euro.
            - Eine Abbuchung über das verfügbare
              Guthaben hinaus wird abgelehnt.
            - Ein Rollback stellt das ursprüngliche
              Guthaben wieder her.
            - Änderungen an anderen Attributen
              bleiben erhalten.
        """
        self._validate_amount(amount)

        self.db.flush()

        user = self._get_user(user_id)

        statement = (
            update(User)
            .where(
                User.user_id == user_id,
                User.cash_balance >= amount
            )
            .values(
                cash_balance=User.cash_balance - amount
            )
            .execution_options(
                synchronize_session=False
            )
        )

        result = self.db.execute(statement)

        if result.rowcount != 1:
            raise ValueError(
                "Das verfügbare Guthaben reicht nicht aus."
            )

        self.db.expire(user, ["cash_balance"])

    def credit_balance(
        self,
        user_id: int,
        amount: Decimal
    ) -> None:
        """Schreibt einen Betrag dem Guthaben gut.

        Args:
            user_id (int): ID des Benutzers.
            amount (Decimal): Gutzuschreibender Betrag.

        Raises:
            ValueError: Bei ungültigem Betrag.
            LookupError: Wenn der Benutzer nicht existiert.
            OverflowError: Wenn das Guthaben den
                speicherbaren Wertebereich überschreitet.

        Test:
            - 1000 Euro Guthaben plus 200 Euro
              ergeben 1200 Euro.
            - Eine Gutschrift von 0 Euro wird abgelehnt.
            - Ein Rollback macht die Gutschrift rückgängig.
            - Änderungen an anderen Attributen
              bleiben erhalten.
        """
        self._validate_amount(amount)

        self.db.flush()

        user = self._get_user(user_id)

        maximum_balance = Decimal(
            "92233720368547758.07"
        )

        statement = (
            update(User)
            .where(
                User.user_id == user_id,
                User.cash_balance <= maximum_balance - amount
            )
            .values(
                cash_balance=User.cash_balance + amount
            )
            .execution_options(
                synchronize_session=False
            )
        )

        result = self.db.execute(statement)

        if result.rowcount != 1:
            raise OverflowError(
                "Das Guthaben überschreitet "
                "den speicherbaren Wertebereich."
            )

        self.db.expire(user, ["cash_balance"])


    def _get_user(self, user_id: int) -> User:
        """Ruft einen Benutzer aus der Datenbank ab.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            User: Gefundener Benutzer.

        Raises:
            LookupError: Wenn der Benutzer nicht existiert.

        Test:
            - Eine vorhandene Benutzer-ID liefert
              den zugehörigen Benutzer.
            - Eine nicht vorhandene Benutzer-ID
              löst einen LookupError aus.
        """
        user = self.db.get(User, user_id)

        if user is None:
            raise LookupError(
                "Der Benutzer wurde nicht gefunden."
            )

        return user

    def _validate_amount(self, amount: Decimal) -> None:
        """Überprüft die Gültigkeit eines Geldbetrags.

        Args:
            amount (Decimal): Zu überprüfender Geldbetrag.

        Returns:
            None

        Raises:
            TypeError: Wenn der Betrag kein Decimal ist.
            ValueError: Wenn der Betrag ungültig ist.
            OverflowError: Wenn der Betrag den
                SQLite-Wertebereich überschreitet.

        Test:
            - Decimal("150.50") wird akzeptiert.
            - Decimal("-100.00") wird abgelehnt.
            - Decimal("0.00") wird abgelehnt.
            - Decimal("12.345") wird abgelehnt.
            - Decimal("NaN") wird abgelehnt.
            - Der float-Wert 12.50 wird abgelehnt.
        """
        if not isinstance(amount, Decimal):
            raise TypeError(
                "Der Geldbetrag muss ein Decimal sein."
            )

        if not amount.is_finite() or amount <= 0:
            raise ValueError(
                "Der Geldbetrag muss größer als 0 sein."
            )

        numerator, denominator = amount.as_integer_ratio()

        cents, remainder = divmod(
            numerator * 100,
            denominator
        )

        if remainder != 0:
            raise ValueError(
                "Der Geldbetrag darf höchstens "
                "zwei Nachkommastellen besitzen."
            )

        if cents > 2**63 - 1:
            raise OverflowError(
                "Der Geldbetrag überschreitet den "
                "speicherbaren Wertebereich."
            )


# End of module
