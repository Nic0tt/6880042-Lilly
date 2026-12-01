
"""Modulbeschreibung

    Dieses Modul berechnet die erwarteten
    Dividendeneinnahmen der Benutzer von DividendLife.

    Es berücksichtigt die aktuell gehaltenen Aktien,
    den festgelegten Steuersatz und die monatlichen
    Ausgaben des jeweiligen Benutzers.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-033.

from datetime import datetime, timezone
from decimal import Decimal
from zoneinfo import ZoneInfo

from Backend.config import CONFIG
from Backend.services.portfolio_service import PortfolioService
from Backend.services.stock_service import StockService
from Backend.services.expense_service import ExpenseService


class DividendService:
    """Berechnet Dividendeneinnahmen und Deckungsgrade."""

    def __init__(
        self,
        portfolio_service: PortfolioService,
        stock_service: StockService,
        expense_service: ExpenseService
    ) -> None:
        """Initialisiert den DividendService.

        Args:
            portfolio_service (PortfolioService):
                Service für Depotpositionen.
            stock_service (StockService):
                Service für Aktieninformationen.
            expense_service (ExpenseService):
                Service für monatliche Ausgaben.

        Test:
            - Die drei übergebenen Services werden gespeichert.
            - Der konfigurierte Steuersatz beträgt 0.30.
            - Ein Steuersatz über 1 wird abgelehnt.
        """
        self.portfolio_service = portfolio_service
        self.stock_service = stock_service
        self.expense_service = expense_service

        self.tax_rate = Decimal(
            str(CONFIG["tax_rate"])
        )

        if (
            not self.tax_rate.is_finite()
            or not Decimal("0") <= self.tax_rate <= Decimal("1")
        ):
            raise ValueError(
                "Der konfigurierte Steuersatz ist ungültig."
            )

    def _validate_period(
        self,
        period: str
    ) -> None:
        """Überprüft den ausgewählten Zeitraum.

        Args:
            period (str): Darstellungszeitraum.

        Raises:
            ValueError: Bei einem ungültigen Zeitraum.

        Test:
            - MONTHLY wird akzeptiert.
            - QUARTERLY wird akzeptiert.
            - YEARLY wird akzeptiert.
            - WEEKLY wird abgelehnt.
        """
        if period not in (
            "MONTHLY",
            "QUARTERLY",
            "YEARLY"
        ):
            raise ValueError(
                "Der ausgewählte Zeitraum ist ungültig."
            )

    def _calculate_stock_dividend(
        self,
        stock_id: int,
        quantity: int
    ) -> Decimal | None:
        """Berechnet die jährliche Bruttodividende.

        Args:
            stock_id (int): ID der Aktie.
            quantity (int): Gehaltene Aktienanzahl.

        Returns:
            Decimal | None: Jährliche Bruttodividende
                oder None bei fehlenden Informationen.

        Test:
            - 100 Aktien mit 6 Euro Dividende
              ergeben 600 Euro.
            - Eine Aktie ohne Dividende ergibt 0 Euro.
            - Eine unbekannte Dividende ergibt None.
            - Bei 0 gehaltenen Aktien werden
              0 Euro zurückgegeben.
        """
        if type(quantity) is not int:
            raise TypeError(
                "Die Aktienanzahl muss ganzzahlig sein."
            )

        if quantity < 0:
            raise ValueError(
                "Die Aktienanzahl darf nicht negativ sein."
            )

        if quantity == 0:
            return Decimal("0.00")

        stock = self.stock_service.get_stock(
            stock_id
        )

        if stock.annual_dividend is None:
            return None

        return quantity * stock.annual_dividend

    def _calculate_net_dividend(
        self,
        gross_dividend: Decimal
    ) -> Decimal:
        """Berechnet die Dividende nach Steuerabzug.

        Args:
            gross_dividend (Decimal): Bruttodividende.

        Returns:
            Decimal: Nettodividende.

        Test:
            - 600 Euro brutto ergeben 420 Euro netto.
            - 100 Euro brutto ergeben 70 Euro netto.
            - 0 Euro brutto ergeben 0 Euro netto.
        """
        return gross_dividend * (
            Decimal("1") - self.tax_rate
        )

    def _convert_dividend_period(
        self,
        annual_dividend: Decimal,
        period: str
    ) -> Decimal:
        """Rechnet eine jährliche Dividende um.

        Args:
            annual_dividend (Decimal): Jährlicher Betrag.
            period (str): Gewünschter Zeitraum.

        Returns:
            Decimal: Betrag für den gewählten Zeitraum.

        Test:
            - 420 Euro jährlich ergeben
              35 Euro monatlich.
            - 420 Euro jährlich ergeben
              105 Euro vierteljährlich.
            - YEARLY gibt den ursprünglichen Betrag zurück.
            - Ein ungültiger Zeitraum wird abgelehnt.
        """
        self._validate_period(period)

        if period == "MONTHLY":
            return annual_dividend / Decimal("12")

        if period == "QUARTERLY":
            return annual_dividend / Decimal("4")

        return annual_dividend

    def calculate_annual_gross_dividends(
        self,
        user_id: int
    ) -> Decimal | None:
        """Berechnet die jährlichen Bruttodividenden.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            Decimal | None: Jährliche Bruttodividenden
                oder None bei fehlenden Informationen.

        Test:
            - Zwei Positionen mit jeweils 300 Euro
              Dividende ergeben insgesamt 600 Euro.
            - Ein leeres Portfolio ergibt 0 Euro.
            - Fehlende Dividendeninformationen einer
              gehaltenen Aktie ergeben None.
        """
        positions = (
            self.portfolio_service.get_portfolio_positions(
                user_id
            )
        )

        total_dividends = Decimal("0.00")

        for position in positions:
            dividend = self._calculate_stock_dividend(
                position.stock_id,
                position.remaining_quantity
            )

            if dividend is None:
                return None

            total_dividends += dividend

        return total_dividends

    def calculate_annual_net_dividends(
        self,
        user_id: int
    ) -> Decimal | None:
        """Berechnet die jährlichen Nettodividenden.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            Decimal | None: Jährliche Nettodividenden.

        Test:
            - 600 Euro brutto ergeben 420 Euro netto.
            - Ein leeres Portfolio ergibt 0 Euro.
            - Unbekannte Bruttodividenden ergeben None.
        """
        gross_dividends = (
            self.calculate_annual_gross_dividends(
                user_id
            )
        )

        if gross_dividends is None:
            return None

        return self._calculate_net_dividend(
            gross_dividends
        )

    def calculate_monthly_net_dividends(
        self,
        user_id: int
    ) -> Decimal | None:
        """Berechnet die monatlichen Nettodividenden.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            Decimal | None: Monatliche Nettodividenden.

        Test:
            - 420 Euro jährlich ergeben 35 Euro monatlich.
            - Ein leeres Portfolio ergibt 0 Euro.
            - Unbekannte Dividenden ergeben None.
        """
        annual_dividends = (
            self.calculate_annual_net_dividends(
                user_id
            )
        )

        if annual_dividends is None:
            return None

        return self._convert_dividend_period(
            annual_dividends,
            "MONTHLY"
        )

    def calculate_quarterly_net_dividends(
        self,
        user_id: int
    ) -> Decimal | None:
        """Berechnet die vierteljährlichen Nettodividenden.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            Decimal | None:
                Vierteljährliche Nettodividenden.

        Test:
            - 420 Euro jährlich ergeben
              105 Euro vierteljährlich.
            - Ein leeres Portfolio ergibt 0 Euro.
            - Unbekannte Dividenden ergeben None.
        """
        annual_dividends = (
            self.calculate_annual_net_dividends(
                user_id
            )
        )

        if annual_dividends is None:
            return None

        return self._convert_dividend_period(
            annual_dividends,
            "QUARTERLY"
        )

    def get_dividend_overview(
        self,
        user_id: int,
        period: str
    ) -> list[dict]:
        """Erstellt die Dividendenübersicht.

        Args:
            user_id (int): ID des Benutzers.
            period (str): Gewünschter Zeitraum.

        Returns:
            list[dict]: Dividendeninformationen
                je gehaltenem Unternehmen.

        Test:
            - Zwei Kaufpositionen derselben Aktie
              werden zusammengefasst.
            - Vollständig verkaufte Positionen
              werden nicht berücksichtigt.
            - MONTHLY liefert monatliche Dividenden.
            - Unbekannte Dividenden werden als
              None gekennzeichnet.
            - Ältere Dividenden werden weiterhin
              angezeigt und gekennzeichnet.
            - Ein leeres Portfolio ergibt eine leere Liste.
        """
        self._validate_period(period)

        positions = (
            self.portfolio_service.get_portfolio_positions(
                user_id
            )
        )

        quantities = {}

        for position in positions:
            stock_id = position.stock_id

            quantities[stock_id] = (
                quantities.get(stock_id, 0)
                + position.remaining_quantity
            )

        overview = []

        local_timezone = ZoneInfo(
            CONFIG["timezone"]
        )

        now = datetime.now(timezone.utc)

        local_now = now.astimezone(
            local_timezone
        )

        for stock_id, quantity in quantities.items():
            stock = self.stock_service.get_stock(
                stock_id
            )

            annual_gross = self._calculate_stock_dividend(
                stock_id,
                quantity
            )

            annual_net = None
            period_gross = None
            period_net = None

            if annual_gross is not None:
                annual_net = self._calculate_net_dividend(
                    annual_gross
                )

                period_gross = self._convert_dividend_period(
                    annual_gross,
                    period
                )

                period_net = self._convert_dividend_period(
                    annual_net,
                    period
                )

            dividend_is_current = False

            if (
                stock.annual_dividend is not None
                and stock.dividend_updated is not None
            ):
                updated_at = stock.dividend_updated

                if updated_at.tzinfo is None:
                    updated_at = updated_at.replace(
                        tzinfo=timezone.utc
                    )

                updated_local = updated_at.astimezone(
                    local_timezone
                )

                dividend_is_current = (
                    updated_at <= now
                    and updated_local.date() == local_now.date()
                )

            overview.append({
                "stock_id": stock.stock_id,
                "company_name": stock.company_name,
                "ticker": stock.ticker,
                "quantity": quantity,
                "annual_dividend_per_share": (
                    stock.annual_dividend
                ),
                "dividend_frequency": (
                    stock.dividend_frequency
                ),
                "annual_gross_dividend": annual_gross,
                "annual_net_dividend": annual_net,
                "gross_dividend": period_gross,
                "net_dividend": period_net,
                "period": period,
                "dividend_updated": stock.dividend_updated,
                "dividend_is_current": dividend_is_current
            })

        return sorted(
            overview,
            key=lambda entry: (
                entry["company_name"].casefold(),
                entry["stock_id"]
            )
        )

    def calculate_coverage_ratio(
        self,
        user_id: int
    ) -> Decimal | None:
        """Berechnet den Deckungsgrad der Ausgaben.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            Decimal | None: Deckungsgrad in Prozent
                oder None bei fehlenden Informationen.

        Test:
            - 35 Euro Dividenden und 200 Euro
              Ausgaben ergeben 17.5 Prozent.
            - 35 Euro Dividenden und 35 Euro
              Ausgaben ergeben 100 Prozent.
            - 35 Euro Dividenden und 10 Euro
              Ausgaben ergeben 350 Prozent.
            - Ohne Ausgaben wird None zurückgegeben.
            - Ohne Dividenden bei vorhandenen
              Ausgaben werden 0 Prozent zurückgegeben.
            - Unbekannte Dividenden ergeben None.
        """
        monthly_expenses = (
            self.expense_service
            .calculate_total_monthly_expenses(user_id)
        )

        if monthly_expenses == 0:
            return None

        monthly_dividends = (
            self.calculate_monthly_net_dividends(
                user_id
            )
        )

        if monthly_dividends is None:
            return None

        return (
            monthly_dividends
            / monthly_expenses
            * Decimal("100")
        )


# End of module
