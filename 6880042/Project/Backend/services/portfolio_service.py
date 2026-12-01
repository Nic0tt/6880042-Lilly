
"""Modulbeschreibung

    Dieses Modul enthält den PortfolioService.
    Er verwaltet Aktienkäufe, Aktienverkäufe,
    Depotpositionen, Transaktionen sowie die
    Berechnung der Depotentwicklung.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-026


import logging

from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from Backend.config import CONFIG
from Backend.models.user import User
from Backend.models.portfolio_position import PortfolioPosition
from Backend.models.portfolio_history import PortfolioHistory
from Backend.models.transaction import Transaction
from Backend.services.bank_service import BankService
from Backend.services.stock_service import StockService


logger = logging.getLogger(__name__)

class PortfolioService:
    """Verwaltet das virtuelle Aktiendepot eines Benutzers."""

    def __init__(self, db: Session) -> None:
        """Initialisiert den PortfolioService.

        Args:
            db (Session): Aktuelle Datenbanksitzung.

        Test:
            - Der PortfolioService verwendet die
              übergebene Datenbanksitzung.
            - BankService und StockService verwenden
              dieselbe Datenbanksitzung.
        """
        self.db = db
        self.stock_service = StockService(db)
        self.bank_service = BankService(db)

    def _validate_quantity(self, quantity: int) -> None:
        """Überprüft die Anzahl der Aktien.

        Args:
            quantity (int): Anzahl der Aktien.

        Raises:
            TypeError: Wenn die Anzahl keine
                ganze Zahl ist.
            ValueError: Wenn die Anzahl kleiner
                oder gleich null ist.
            OverflowError: Wenn die Anzahl den
                speicherbaren Wertebereich überschreitet.

        Test:
            - Die Anzahl 10 wird akzeptiert.
            - Die Anzahl 0 wird abgelehnt.
            - Die Anzahl -5 wird abgelehnt.
            - Die Anzahl 2.5 wird abgelehnt.
            - Der Wahrheitswert True wird abgelehnt.
            - Eine Anzahl über 2**63 - 1 wird abgelehnt.
        """
        if type(quantity) is not int:
            raise TypeError(
                "Die Aktienanzahl muss eine ganze Zahl sein."
            )

        if quantity <= 0:
            raise ValueError(
                "Die Aktienanzahl muss größer als 0 sein."
            )

        if quantity > 2**63 - 1:
            raise OverflowError(
                "Die Aktienanzahl ist zu groß."
            )

    def _calculate_transaction_amount(
        self,
        quantity: int,
        price: Decimal
    ) -> Decimal:
        """Berechnet den Gesamtbetrag einer Transaktion.

        Args:
            quantity (int): Anzahl der Aktien.
            price (Decimal): Preis je Aktie in Euro.

        Returns:
            Decimal: Gesamtbetrag der Transaktion.

        Raises:
            TypeError: Bei einem ungültigen Datentyp.
            ValueError: Bei einer ungültigen Anzahl
                oder einem ungültigen Aktienpreis.
            OverflowError: Wenn der Betrag den
                speicherbaren Wertebereich überschreitet.

        Test:
            - 10 Aktien zu 150 Euro ergeben 1500 Euro.
            - 3 Aktien zu 12.35 Euro ergeben 37.05 Euro.
            - Ein negativer Aktienpreis wird abgelehnt.
            - Ein Preis mit mehr als zwei relevanten
              Nachkommastellen wird abgelehnt.
            - Ein zu großer Gesamtbetrag wird abgelehnt.
        """
        self._validate_quantity(quantity)

        if not isinstance(price, Decimal):
            raise TypeError(
                "Der Aktienpreis muss ein Decimal sein."
            )

        if not price.is_finite() or price <= 0:
            raise ValueError(
                "Der Aktienpreis muss größer als 0 sein."
            )

        numerator, denominator = price.as_integer_ratio()

        price_cents, remainder = divmod(
            numerator * 100,
            denominator
        )

        if remainder != 0:
            raise ValueError(
                "Der Aktienpreis darf höchstens "
                "zwei Nachkommastellen besitzen."
            )

        total_cents = quantity * price_cents

        if total_cents > 2**63 - 1:
            raise OverflowError(
                "Der Transaktionsbetrag ist zu groß."
            )

        return Decimal(total_cents).scaleb(-2)

    def _get_position(
        self,
        user_id: int,
        position_id: int
    ) -> PortfolioPosition:
        """Ruft eine Depotposition des Benutzers ab.

        Args:
            user_id (int): ID des Benutzers.
            position_id (int): ID der Depotposition.

        Returns:
            PortfolioPosition: Gefundene Depotposition.

        Raises:
            LookupError: Wenn die Position nicht existiert
                oder einem anderen Benutzer gehört.

        Test:
            - Eine eigene Position wird zurückgegeben.
            - Eine fremde Position wird abgelehnt.
            - Eine unbekannte Position wird abgelehnt.
        """
        statement = select(PortfolioPosition).where(
            PortfolioPosition.position_id == position_id,
            PortfolioPosition.user_id == user_id
        )

        position = self.db.execute(
            statement
        ).scalar_one_or_none()

        if position is None:
            raise LookupError(
                "Die Depotposition wurde nicht gefunden."
            )

        return position

    def get_position(
        self,
        user_id: int,
        position_id: int
    ) -> PortfolioPosition:
        """Ruft eine Depotposition für andere Komponenten ab.

        Args:
            user_id (int): ID des Benutzers.
            position_id (int): ID der Depotposition.

        Returns:
            PortfolioPosition: Gefundene Depotposition.

        Raises:
            LookupError: Wenn keine eigene Position
                mit der angegebenen ID existiert.

        Test:
            - Eine vorhandene eigene Position
              wird zurückgegeben.
            - Eine fremde Position führt zu
              einem LookupError.
        """
        return self._get_position(
            user_id,
            position_id
        )

    def get_portfolio_positions(
        self,
        user_id: int
    ) -> list[PortfolioPosition]:
        """Ruft alle offenen Depotpositionen ab.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            list[PortfolioPosition]: Liste der offenen
                Depotpositionen des Benutzers.

        Test:
            - Zwei offene Positionen werden zurückgegeben.
            - Vollständig verkaufte Positionen werden
              nicht zurückgegeben.
            - Positionen anderer Benutzer werden
              nicht zurückgegeben.
            - Ein leeres Depot ergibt eine leere Liste.
        """
        statement = (
            select(PortfolioPosition)
            .where(
                PortfolioPosition.user_id == user_id,
                PortfolioPosition.remaining_quantity > 0
            )
            .order_by(
                PortfolioPosition.purchase_date,
                PortfolioPosition.position_id
            )
        )

        return list(
            self.db.scalars(statement).all()
        )

    def get_max_sellable_quantity(
        self,
        user_id: int,
        position_id: int
    ) -> int:
        """Ermittelt die maximal verkaufbare Aktienanzahl.

        Args:
            user_id (int): ID des Benutzers.
            position_id (int): ID der Depotposition.

        Returns:
            int: Verbleibende Aktienanzahl.

        Raises:
            LookupError: Wenn die Position nicht existiert
                oder einem anderen Benutzer gehört.

        Test:
            - Eine Position mit 10 verbleibenden Aktien
              ergibt eine maximal verkaufbare Anzahl von 10.
            - Eine vollständig verkaufte Position ergibt 0.
            - Eine fremde Position wird abgelehnt.
        """
        position = self._get_position(
            user_id,
            position_id
        )

        return position.remaining_quantity


    def _create_position(
        self,
        user_id: int,
        stock_id: int,
        quantity: int,
        price: Decimal
    ) -> PortfolioPosition:
        """Erstellt eine neue Depotposition.

        Args:
            user_id (int): ID des Benutzers.
            stock_id (int): ID der Aktie.
            quantity (int): Gekaufte Aktienanzahl.
            price (Decimal): Kaufpreis je Aktie.

        Returns:
            PortfolioPosition: Neue Depotposition.

        Test:
            - Ein Kauf von 10 Aktien erzeugt eine
              Position mit 10 ursprünglichen und
              10 verbleibenden Aktien.
            - Zwei Käufe derselben Aktie erzeugen
              zwei unterschiedliche Positionen.
            - Eine negative Aktienanzahl wird abgelehnt.
        """
        self._calculate_transaction_amount(
            quantity,
            price
        )

        self.bank_service.get_balance(user_id)
        self.stock_service.get_stock(stock_id)

        position = PortfolioPosition(
            user_id=user_id,
            stock_id=stock_id,
            purchase_date=datetime.now(
                timezone.utc
            ).replace(tzinfo=None),
            original_quantity=quantity,
            remaining_quantity=quantity,
            purchase_price=price
        )

        self.db.add(position)
        self.db.flush()

        return position

    def _reduce_position(
        self,
        position: PortfolioPosition,
        quantity: int
    ) -> None:
        """Reduziert die verbleibende Aktienanzahl.

        Args:
            position (PortfolioPosition): Depotposition.
            quantity (int): Verkaufte Aktienanzahl.

        Raises:
            ValueError: Wenn die Verkaufsmenge den
                verfügbaren Bestand überschreitet.

        Test:
            - 10 vorhandene Aktien minus 4 verkaufte
              Aktien ergeben 6 verbleibende Aktien.
            - Die ursprüngliche Kaufmenge bleibt 10.
            - Ein vollständiger Verkauf ergibt 0.
            - Ein Verkauf über den Bestand hinaus
              wird abgelehnt.
        """
        self._validate_quantity(quantity)

        self.db.flush()

        statement = (
            update(PortfolioPosition)
            .where(
                PortfolioPosition.position_id
                == position.position_id,
                PortfolioPosition.remaining_quantity
                >= quantity
            )
            .values(
                remaining_quantity=(
                    PortfolioPosition.remaining_quantity
                    - quantity
                )
            )
            .execution_options(
                synchronize_session=False
            )
        )

        result = self.db.execute(statement)

        if result.rowcount != 1:
            raise ValueError(
                "Die Verkaufsmenge überschreitet "
                "den verfügbaren Aktienbestand."
            )

        self.db.expire(
            position,
            ["remaining_quantity"]
        )

    def _create_transaction(
        self,
        position_id: int,
        transaction_type: str,
        quantity: int,
        price: Decimal,
        total_amount: Decimal
    ) -> Transaction:
        """Erstellt einen Transaktionseintrag.

        Args:
            position_id (int): ID der Depotposition.
            transaction_type (str): BUY oder SELL.
            quantity (int): Gehandelte Aktienanzahl.
            price (Decimal): Preis je Aktie.
            total_amount (Decimal): Gesamtbetrag.

        Returns:
            Transaction: Neue Transaktion.

        Raises:
            ValueError: Bei ungültigem Transaktionstyp
                oder abweichendem Gesamtbetrag.
            LookupError: Bei unbekannter Depotposition.
            TypeError: Bei ungültigem Datentyp.

        Test:
            - Ein Kauf von 10 Aktien zu 150 Euro
              erzeugt eine BUY-Transaktion über 1500 Euro.
            - Ein Verkauf von 4 Aktien zu 160 Euro
              erzeugt eine SELL-Transaktion über 640 Euro.
            - Der Transaktionstyp UNKNOWN wird abgelehnt.
            - Ein abweichender Gesamtbetrag wird abgelehnt.
        """
        if transaction_type not in ("BUY", "SELL"):
            raise ValueError(
                "Der Transaktionstyp ist ungültig."
            )

        expected_amount = (
            self._calculate_transaction_amount(
                quantity,
                price
            )
        )

        if not isinstance(total_amount, Decimal):
            raise TypeError(
                "Der Gesamtbetrag muss ein Decimal sein."
            )

        if (
            not total_amount.is_finite()
            or total_amount != expected_amount
        ):
            raise ValueError(
                "Der Gesamtbetrag ist nicht korrekt."
            )

        position = self.db.get(
            PortfolioPosition,
            position_id
        )

        if position is None:
            raise LookupError(
                "Die Depotposition wurde nicht gefunden."
            )

        transaction = Transaction(
            position_id=position_id,
            transaction_type=transaction_type,
            transaction_date=datetime.now(
                timezone.utc
            ).replace(tzinfo=None),
            quantity=quantity,
            transaction_price=price,
            total_amount=expected_amount
        )

        self.db.add(transaction)
        self.db.flush()

        return transaction

    def get_max_buyable_quantity(
        self,
        user_id: int,
        stock_id: int
    ) -> int:
        """Berechnet die maximal kaufbare Aktienanzahl.

        Args:
            user_id (int): ID des Benutzers.
            stock_id (int): ID der Aktie.

        Returns:
            int: Maximal kaufbare ganze Aktien.

        Test:
            - 13000 Euro Guthaben bei einem Kurs
              von 150 Euro ergeben 86 Aktien.
            - 100 Euro Guthaben bei einem Kurs
              von 150 Euro ergeben 0 Aktien.
            - Ein fehlender oder veralteter Kurs
              ergibt 0 kaufbare Aktien.
        """
        balance = self.bank_service.get_balance(
            user_id
        )

        stock = self.stock_service.get_stock(
            stock_id
        )

        if not self.stock_service.is_stock_data_current(
            stock_id
        ):
            return 0

        balance_cents = int(
            balance * Decimal("100")
        )

        price_cents = int(
            stock.current_price * Decimal("100")
        )

        return balance_cents // price_cents

    def _verify_stock_price(
        self,
        stock_id: int,
        confirmed_price: Decimal
    ) -> Decimal:
        """Überprüft den bestätigten Aktienkurs.

        Args:
            stock_id (int): ID der Aktie.
            confirmed_price (Decimal): Vom Benutzer
                bestätigter Aktienkurs.

        Returns:
            Decimal: Überprüfter Aktienkurs.

        Raises:
            ValueError: Bei einem ungültigen,
                veralteten oder geänderten Aktienkurs.

        Test:
            - Ein bestätigter Kurs von 150 Euro
              entspricht dem aktuellen Kurs.
            - Ein geänderter Kurs von 155 Euro
              führt zur Ablehnung.
            - Ein veralteter Aktienkurs wird abgelehnt.
            - Ein negativer bestätigter Kurs
              wird abgelehnt.
        """
        self._calculate_transaction_amount(
            1,
            confirmed_price
        )

        stock = self.stock_service.get_stock(
            stock_id
        )

        if not self.stock_service.is_stock_data_current(
            stock_id
        ):
            raise ValueError(
                "Es liegt kein ausreichend "
                "aktueller Aktienkurs vor."
            )

        current_price = stock.current_price

        if current_price != confirmed_price:
            raise ValueError(
                "Der Aktienkurs hat sich geändert. "
                "Bitte bestätige den neuen Aktienkurs."
            )

        return current_price


    def buy_stock(
        self,
        user_id: int,
        stock_id: int,
        quantity: int,
        confirmed_price: Decimal
    ) -> Transaction:
        """Kauft Aktien für einen Benutzer.

        Args:
            user_id (int): ID des Benutzers.
            stock_id (int): ID der Aktie.
            quantity (int): Zu kaufende Aktienanzahl.
            confirmed_price (Decimal): Bestätigter
                Kaufpreis je Aktie.

        Returns:
            Transaction: Erstellte Kauftransaktion.

        Test:
            - Der Kauf von 10 Aktien zu 150 Euro
              reduziert das Guthaben um 1500 Euro.
            - Ein erfolgreicher Kauf erstellt eine
              Depotposition und eine BUY-Transaktion.
            - Bei gültigen Kursen wird ein
              BUY-Historieneintrag erstellt.
            - Unzureichendes Guthaben verhindert den Kauf.
            - Ein Datenbankfehler macht sämtliche
              Änderungen des Kaufs rückgängig.
        """
        self._validate_quantity(quantity)

        with self.db.begin_nested():

            price = self._verify_stock_price(
                stock_id,
                confirmed_price
            )

            total_amount = (
                self._calculate_transaction_amount(
                    quantity,
                    price
                )
            )

            self.bank_service.debit_balance(
                user_id,
                total_amount
            )

            position = self._create_position(
                user_id,
                stock_id,
                quantity,
                price
            )

            transaction = self._create_transaction(
                position.position_id,
                "BUY",
                quantity,
                price,
                total_amount
            )

            self.save_portfolio_history(
                user_id,
                "BUY"
            )

        return transaction

    def sell_stock(
        self,
        user_id: int,
        position_id: int,
        quantity: int,
        confirmed_price: Decimal
    ) -> Transaction:
        """Verkauft Aktien aus einer Depotposition.

        Args:
            user_id (int): ID des Benutzers.
            position_id (int): ID der Depotposition.
            quantity (int): Zu verkaufende Aktienanzahl.
            confirmed_price (Decimal): Bestätigter
                Verkaufspreis je Aktie.

        Returns:
            Transaction: Erstellte Verkaufstransaktion.

        Test:
            - Der Verkauf von 4 Aktien zu 160 Euro
              erhöht das Guthaben um 640 Euro.
            - Die verbleibende Aktienanzahl wird reduziert.
            - Bei gültigen Kursen wird ein
              SELL-Historieneintrag erstellt.
            - Eine zu große Verkaufsmenge wird abgelehnt.
            - Fremde Depotpositionen werden abgelehnt.
            - Ein Datenbankfehler macht sämtliche
              Änderungen des Verkaufs rückgängig.
        """
        self._validate_quantity(quantity)

        with self.db.begin_nested():

            position = self._get_position(
                user_id,
                position_id
            )

            price = self._verify_stock_price(
                position.stock_id,
                confirmed_price
            )

            total_amount = (
                self._calculate_transaction_amount(
                    quantity,
                    price
                )
            )

            self._reduce_position(
                position,
                quantity
            )

            self.bank_service.credit_balance(
                user_id,
                total_amount
            )

            transaction = self._create_transaction(
                position.position_id,
                "SELL",
                quantity,
                price,
                total_amount
            )

            self.save_portfolio_history(
                user_id,
                "SELL"
            )

        return transaction


    def _calculate_position_value(
        self,
        position: PortfolioPosition
    ) -> Decimal | None:
        """Berechnet den aktuellen Wert einer Depotposition.

        Args:
            position (PortfolioPosition): Depotposition.

        Returns:
            Decimal | None: Aktueller Positionswert
                oder None bei fehlendem Aktienkurs.

        Test:
            - 10 Aktien zu 160 Euro ergeben 1600 Euro.
            - 0 verbleibende Aktien ergeben 0 Euro.
            - Ein fehlender Aktienkurs ergibt None.
        """
        if position.remaining_quantity == 0:
            return Decimal("0.00")

        stock = self.stock_service.get_stock(
            position.stock_id
        )

        if (
            stock.current_price is None
            or stock.current_price <= 0
        ):
            return None

        return (
            position.remaining_quantity
            * stock.current_price
        )

    def _calculate_position_cost(
        self,
        position: PortfolioPosition
    ) -> Decimal:
        """Berechnet die Kosten der verbleibenden Aktien.

        Args:
            position (PortfolioPosition): Depotposition.

        Returns:
            Decimal: Anschaffungskosten der Restmenge.

        Test:
            - 10 Aktien zu 150 Euro ergeben 1500 Euro.
            - Nach einem Teilverkauf ergeben
              6 Aktien zu 150 Euro insgesamt 900 Euro.
            - Eine vollständig verkaufte Position
              ergibt 0 Euro.
        """
        return (
            position.remaining_quantity
            * position.purchase_price
        )

    def calculate_portfolio_value(
        self,
        user_id: int
    ) -> Decimal | None:
        """Berechnet den Gesamtwert des Aktiendepots.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            Decimal | None: Gesamtwert des Depots
                oder None bei fehlenden Aktienkursen.

        Test:
            - Positionen im Wert von 1600 und
              800 Euro ergeben 2400 Euro.
            - Ein leeres Depot ergibt 0 Euro.
            - Ein fehlender Kurs einer offenen
              Position ergibt None.
        """
        positions = self.get_portfolio_positions(
            user_id
        )

        total_value = Decimal("0.00")

        for position in positions:
            value = self._calculate_position_value(
                position
            )

            if value is None:
                return None

            total_value += value

        return total_value

    def calculate_unrealized_profit_loss(
        self,
        user_id: int
    ) -> Decimal | None:
        """Berechnet den nicht realisierten Gewinn oder Verlust.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            Decimal | None: Nicht realisierter Gewinn
                oder Verlust in Euro.

        Test:
            - Depotwert 1600 Euro minus Kosten
              von 1500 Euro ergibt 100 Euro Gewinn.
            - Depotwert 1400 Euro minus Kosten
              von 1500 Euro ergibt 100 Euro Verlust.
            - Ein leeres Depot ergibt 0 Euro.
            - Ein fehlender Aktienkurs ergibt None.
        """
        portfolio_value = (
            self.calculate_portfolio_value(user_id)
        )

        if portfolio_value is None:
            return None

        positions = self.get_portfolio_positions(
            user_id
        )

        total_cost = sum(
            (
                self._calculate_position_cost(position)
                for position in positions
            ),
            Decimal("0.00")
        )

        return portfolio_value - total_cost

    def calculate_unrealized_profit_loss_percentage(
        self,
        user_id: int
    ) -> Decimal | None:
        """Berechnet den nicht realisierten Gewinn in Prozent.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            Decimal | None: Prozentualer Gewinn
                oder Verlust.

        Test:
            - 100 Euro Gewinn bei 1000 Euro
              Anschaffungskosten ergeben 10 Prozent.
            - 100 Euro Verlust bei 1000 Euro
              Anschaffungskosten ergeben -10 Prozent.
            - Ein leeres Depot ergibt 0 Prozent.
            - Fehlende Aktienkurse ergeben None.
        """
        profit_loss = (
            self.calculate_unrealized_profit_loss(
                user_id
            )
        )

        if profit_loss is None:
            return None

        positions = self.get_portfolio_positions(
            user_id
        )

        total_cost = sum(
            (
                self._calculate_position_cost(position)
                for position in positions
            ),
            Decimal("0.00")
        )

        if total_cost == 0:
            return Decimal("0.00")

        return (
            profit_loss
            / total_cost
            * Decimal("100")
        )

    def calculate_realized_profit_loss(
        self,
        user_id: int,
        transaction_id: int
    ) -> Decimal:
        """Berechnet den realisierten Gewinn eines Verkaufs.

        Args:
            user_id (int): ID des Benutzers.
            transaction_id (int): ID der Transaktion.

        Returns:
            Decimal: Realisierter Gewinn oder Verlust.

        Raises:
            LookupError: Bei einer unbekannten oder
                fremden Transaktion.
            ValueError: Wenn keine Verkaufstransaktion
                vorliegt.

        Test:
            - 4 Aktien mit Kaufkurs 150 Euro und
              Verkaufskurs 160 Euro ergeben 40 Euro Gewinn.
            - 4 Aktien mit Kaufkurs 150 Euro und
              Verkaufskurs 140 Euro ergeben -40 Euro.
            - Eine Kauftransaktion wird abgelehnt.
            - Eine fremde Transaktion wird abgelehnt.
        """
        statement = (
            select(Transaction, PortfolioPosition)
            .join(
                PortfolioPosition,
                Transaction.position_id
                == PortfolioPosition.position_id
            )
            .where(
                Transaction.transaction_id
                == transaction_id,
                PortfolioPosition.user_id == user_id
            )
        )

        result = self.db.execute(
            statement
        ).one_or_none()

        if result is None:
            raise LookupError(
                "Die Transaktion wurde nicht gefunden."
            )

        transaction, position = result

        if transaction.transaction_type != "SELL":
            raise ValueError(
                "Ein realisierter Gewinn kann nur "
                "für Verkäufe berechnet werden."
            )

        purchase_cost = (
            transaction.quantity
            * position.purchase_price
        )

        return (
            transaction.total_amount
            - purchase_cost
        )

    # KI-Unterstützung: Implementierungsvorschlag
    # Siehe KI-Log: KI-066.

    def calculate_invested_capital(
        self,
        user_id: int
    ) -> Decimal:
        """Berechnet das investierte Kapital.

        Das investierte Kapital ist der ursprüngliche Einkaufswert
        der noch gehaltenen Aktien. Bereits verkaufte Aktien
        zählen nicht mehr dazu.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            Decimal: Einkaufswert aller gehaltenen Aktien in Euro.

        Test:
            - Zwei Positionen mit 1500 und 900 Euro ergeben
              2400 Euro.
            - Ein leeres Depot ergibt 0 Euro.
            - Nach einem Teilverkauf zählt nur die Restmenge.
            - Positionen anderer Benutzer werden ignoriert.
        """
        return sum(
            (
                self._calculate_position_cost(position)
                for position in self.get_portfolio_positions(
                    user_id
                )
            ),
            Decimal("0.00")
        )

    def calculate_total_realized_profit_loss(
        self,
        user_id: int
    ) -> Decimal:
        """Berechnet die Summe aller realisierten Gewinne und Verluste.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            Decimal: Summe über alle Verkäufe in Euro.

        Test:
            - Ein Verkauf mit 90 Euro Gewinn ergibt 90 Euro.
            - Ein Gewinn von 90 und ein Verlust von 40 Euro
              ergeben 50 Euro.
            - Ohne Verkäufe ergibt die Summe 0 Euro.
            - Verkäufe anderer Benutzer werden ignoriert.
        """
        statement = (
            select(Transaction, PortfolioPosition)
            .join(
                PortfolioPosition,
                Transaction.position_id
                == PortfolioPosition.position_id
            )
            .where(
                PortfolioPosition.user_id == user_id,
                Transaction.transaction_type == "SELL"
            )
        )

        return sum(
            (
                transaction.total_amount
                - transaction.quantity * position.purchase_price
                for transaction, position
                in self.db.execute(statement).all()
            ),
            Decimal("0.00")
        )

    def calculate_realized_profit_loss_percentage(
        self,
        user_id: int,
        transaction_id: int
    ) -> Decimal:
        """Berechnet den realisierten Gewinn in Prozent.

        Args:
            user_id (int): ID des Benutzers.
            transaction_id (int): ID der Transaktion.

        Returns:
            Decimal: Prozentualer Gewinn oder Verlust.

        Test:
            - Kaufkurs 100 Euro und Verkaufskurs
              120 Euro ergeben 20 Prozent Gewinn.
            - Kaufkurs 100 Euro und Verkaufskurs
              80 Euro ergeben -20 Prozent Verlust.
            - Eine fremde Transaktion wird abgelehnt.
        """
        profit_loss = (
            self.calculate_realized_profit_loss(
                user_id,
                transaction_id
            )
        )

        transaction = self.db.get(
            Transaction,
            transaction_id
        )

        position = self._get_position(
            user_id,
            transaction.position_id
        )

        purchase_cost = (
            transaction.quantity
            * position.purchase_price
        )

        return (
            profit_loss
            / purchase_cost
            * Decimal("100")
        )

    def get_transaction_history(
        self,
        user_id: int
    ) -> list[Transaction]:
        """Ruft die Transaktionshistorie des Benutzers ab.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            list[Transaction]: Käufe und Verkäufe,
                absteigend nach Transaktionszeitpunkt.

        Test:
            - Käufe und Verkäufe werden zurückgegeben.
            - Die neueste Transaktion steht zuerst.
            - Vollständig verkaufte Positionen bleiben
              in der Transaktionshistorie enthalten.
            - Fremde Transaktionen werden ausgeschlossen.
            - Ohne Transaktionen wird eine leere Liste
              zurückgegeben.
        """
        statement = (
            select(Transaction)
            .join(
                PortfolioPosition,
                Transaction.position_id
                == PortfolioPosition.position_id
            )
            .where(
                PortfolioPosition.user_id == user_id
            )
            .order_by(
                Transaction.transaction_date.desc(),
                Transaction.transaction_id.desc()
            )
        )

        return list(
            self.db.scalars(statement).all()
        )

    def get_portfolio_overview(
        self,
        user_id: int
    ) -> list[dict]:
        """Erstellt eine gruppierte Depotübersicht.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            list[dict]: Nach Aktien gruppierte Positionen
                mit Beständen, Kosten, Werten und Gewinnen.

        Test:
            - Zwei Kaufpositionen derselben Aktie
              werden in einer Gruppe zusammengefasst.
            - Unterschiedliche Aktien ergeben
              unterschiedliche Gruppen.
            - Die Anschaffungskosten werden addiert.
            - Fehlende Kurse ergeben None für den
              Positionswert und Gewinn.
            - Vollständig verkaufte Positionen
              werden nicht angezeigt.
        """
        positions = self.get_portfolio_positions(
            user_id
        )

        groups = {}

        for position in positions:
            stock = self.stock_service.get_stock(
                position.stock_id
            )

            value = self._calculate_position_value(
                position
            )

            cost = self._calculate_position_cost(
                position
            )

            profit_loss = (
                value - cost
                if value is not None
                else None
            )

            profit_loss_percentage = (
                profit_loss / cost * Decimal("100")
                if profit_loss is not None and cost > 0
                else None
            )

            if stock.stock_id not in groups:
                groups[stock.stock_id] = {
                    "stock_id": stock.stock_id,
                    "company_name": stock.company_name,
                    "ticker": stock.ticker,
                    "quantity": 0,
                    "current_price": stock.current_price,
                    "price_is_current": (
                        self.stock_service
                        .is_stock_data_current(
                            stock.stock_id
                        )
                    ),
                    "total_cost": Decimal("0.00"),
                    "current_value": Decimal("0.00"),
                    "positions": []
                }

            group = groups[stock.stock_id]

            group["quantity"] += (
                position.remaining_quantity
            )

            group["total_cost"] += cost

            if (
                group["current_value"] is None
                or value is None
            ):
                group["current_value"] = None
            else:
                group["current_value"] += value

            group["positions"].append({
                "position_id": position.position_id,
                "purchase_date": position.purchase_date,
                "original_quantity": (
                    position.original_quantity
                ),
                "remaining_quantity": (
                    position.remaining_quantity
                ),
                "purchase_price": position.purchase_price,
                "total_cost": cost,
                "current_value": value,
                "profit_loss": profit_loss,
                "profit_loss_percentage": (
                    profit_loss_percentage
                )
            })

        for group in groups.values():

            group["average_purchase_price"] = (
                group["total_cost"]
                / group["quantity"]
            )

            if group["current_value"] is None:
                group["profit_loss"] = None
                group["profit_loss_percentage"] = None

            else:
                group["profit_loss"] = (
                    group["current_value"]
                    - group["total_cost"]
                )

                group["profit_loss_percentage"] = (
                    group["profit_loss"]
                    / group["total_cost"]
                    * Decimal("100")
                )

        return sorted(
            groups.values(),
            key=lambda group: (
                group["company_name"].casefold(),
                group["stock_id"]
            )
        )

    def _daily_history_exists(
        self,
        user_id: int,
        recording_date: date
    ) -> bool:
        """Überprüft einen täglichen Historieneintrag.

        Args:
            user_id (int): ID des Benutzers.
            recording_date (date): Lokales Datum.

        Returns:
            bool: True, wenn bereits ein täglicher
                Eintrag für dieses Datum existiert.

        Test:
            - Ohne täglichen Eintrag wird False
              zurückgegeben.
            - Mit täglichem Eintrag wird True
              zurückgegeben.
            - BUY-Einträge werden nicht als
              tägliche Einträge berücksichtigt.
            - Einträge anderer Benutzer werden
              nicht berücksichtigt.
        """
        local_timezone = ZoneInfo(
            CONFIG["timezone"]
        )

        local_start = datetime.combine(
            recording_date,
            datetime.min.time(),
            tzinfo=local_timezone
        )

        local_end = datetime.combine(
            recording_date + timedelta(days=1),
            datetime.min.time(),
            tzinfo=local_timezone
        )

        start = local_start.astimezone(
            timezone.utc
        ).replace(tzinfo=None)

        end = local_end.astimezone(
            timezone.utc
        ).replace(tzinfo=None)

        statement = select(
            PortfolioHistory.portfolio_history_id
        ).where(
            PortfolioHistory.user_id == user_id,
            PortfolioHistory.recording_type == "DAILY",
            PortfolioHistory.recorded_at >= start,
            PortfolioHistory.recorded_at < end
        ).limit(1)

        result = self.db.execute(
            statement
        ).scalar_one_or_none()

        return result is not None

    def save_portfolio_history(
        self,
        user_id: int,
        recording_type: str
    ) -> PortfolioHistory | None:
        """Speichert den aktuellen Depotwert.

        Args:
            user_id (int): ID des Benutzers.
            recording_type (str): INITIAL, BUY,
                SELL oder DAILY.

        Returns:
            PortfolioHistory | None: Neuer Eintrag
                oder None, wenn keine Speicherung
                möglich oder erforderlich ist.

        Raises:
            ValueError: Bei ungültigem Eintragstyp.
            LookupError: Bei unbekanntem Benutzer.
            OverflowError: Bei zu großem Depotwert.

        Test:
            - Ein leeres Depot wird mit 0 Euro gespeichert.
            - Ein Depotwert von 1500 Euro wird gespeichert.
            - Veraltete Kurse verhindern die Speicherung.
            - Fehlende Kurse verhindern die Speicherung.
            - Ein zweiter DAILY-Eintrag am selben
              Tag wird nicht erstellt.
            - Ein ungültiger Eintragstyp wird abgelehnt.
        """
        valid_types = (
            "INITIAL",
            "BUY",
            "SELL",
            "DAILY"
        )

        if recording_type not in valid_types:
            raise ValueError(
                "Der Historientyp ist ungültig."
            )

        self.bank_service.get_balance(user_id)

        now = datetime.now(timezone.utc)

        local_date = now.astimezone(
            ZoneInfo(CONFIG["timezone"])
        ).date()

        if recording_type == "DAILY":

            if self._daily_history_exists(
                user_id,
                local_date
            ):
                return None

        positions = self.get_portfolio_positions(
            user_id
        )

        for position in positions:

            if not self.stock_service.is_stock_data_current(
                position.stock_id
            ):
                return None

        portfolio_value = (
            self.calculate_portfolio_value(
                user_id
            )
        )

        if portfolio_value is None:
            return None

        maximum_value = Decimal(
            "92233720368547758.07"
        )

        if portfolio_value > maximum_value:
            raise OverflowError(
                "Der Depotwert überschreitet "
                "den speicherbaren Wertebereich."
            )

        history_entry = PortfolioHistory(
            user_id=user_id,
            portfolio_value=portfolio_value,
            recorded_at=now.replace(tzinfo=None),
            recording_type=recording_type
        )

        self.db.add(history_entry)
        self.db.flush()

        return history_entry

    def save_all_portfolio_histories(self) -> None:
        """Speichert die täglichen Depotwerte aller Benutzer.

        Die Methode wird später vom Scheduler mit einer
        eigenen Datenbanksitzung aufgerufen. Jeder Benutzer
        wird innerhalb einer separaten Transaktion verarbeitet.

        Test:
            - Zwei Benutzer erhalten jeweils einen
              täglichen Historieneintrag.
            - Ein erneuter Aufruf erzeugt keine
              zusätzlichen täglichen Einträge.
            - Ein Benutzer mit veralteten Kursen
              erhält keinen neuen Eintrag.
            - Ein Fehler bei einem Benutzer verhindert
              nicht die Verarbeitung weiterer Benutzer.
        """
        statement = select(
            User.user_id
        ).order_by(
            User.user_id
        )

        user_ids = list(
            self.db.scalars(statement).all()
        )

        self.db.rollback()

        for user_id in user_ids:

            try:
                self.save_portfolio_history(
                    user_id,
                    "DAILY"
                )

                self.db.commit()

            except Exception:
                self.db.rollback()

                logger.exception(
                    "Depotentwicklung für Benutzer %s "
                    "konnte nicht gespeichert werden.",
                    user_id
                )

    def get_portfolio_history(
        self,
        user_id: int
    ) -> list[PortfolioHistory]:
        """Ruft die historische Depotentwicklung ab.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            list[PortfolioHistory]: Historieneinträge
                in chronologischer Reihenfolge.

        Test:
            - Mehrere Einträge werden chronologisch
              sortiert zurückgegeben.
            - Einträge anderer Benutzer werden
              ausgeschlossen.
            - Ohne Historieneinträge wird eine
              leere Liste zurückgegeben.
        """
        statement = (
            select(PortfolioHistory)
            .where(
                PortfolioHistory.user_id == user_id
            )
            .order_by(
                PortfolioHistory.recorded_at,
                PortfolioHistory.portfolio_history_id
            )
        )

        return list(
            self.db.scalars(statement).all()
        )



# End of module
