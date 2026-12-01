
""" Modulbeschreibung

    Ruft Aktieninformationen der DAX-Unternehmen
    von TraderFox ab und verarbeitet diese für
    die Anwendung DividendLife.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-019.

import json
import re
import logging

from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from urllib.parse import urljoin
from Backend.models.stock_price_history import StockPriceHistory

import requests

from bs4 import BeautifulSoup
from sqlalchemy import select
from sqlalchemy.orm import Session

from Backend.config import CONFIG
from Backend.models.stock import Stock

logger = logging.getLogger(__name__)

class StockService:
    """Verwaltet die allgemeinen Aktieninformationen.

    Attributes:
        db (Session): Aktuelle Datenbanksitzung.
        source_url (str): Adresse der DAX-Übersicht.
        request_timeout (int): Maximale Wartezeit
            eines HTTP-Abrufs in Sekunden.
    """

    # Höchste als plausibel akzeptierte Jahresrendite in Prozent.
    MAX_PLAUSIBLE_YIELD = Decimal("15")

    def __init__(self, db: Session) -> None:
        """Initialisiert den StockService.

        Args:
            db (Session): Aktuelle Datenbanksitzung.

        Returns:
            None

        Test:
            - Die übergebene Datenbanksitzung
              wird im Attribut db gespeichert.
            - Die Datenquellen-URL und der Timeout
              werden aus config.json übernommen.
        """
        self.db = db
        self.source_url = CONFIG["source_url"]
        self.request_timeout = CONFIG[
            "stock_request_timeout"
        ]

    def _fetch_stock_data(self) -> list[dict]:
        """Ruft die DAX-Aktienübersicht ab.

        Returns:
            list[dict]: Ausgelesene Rohdaten der Aktien.

        Raises:
            requests.RequestException: Bei einem
                fehlgeschlagenen HTTP-Abruf.
            ValueError: Bei fehlender Aktientabelle
                oder fehlenden Aktienzeilen.

        Test:
            - Eine gültige DAX-Tabelle mit 40 Aktien
              liefert 40 Datensätze.
            - Eine HTML-Seite ohne die Tabelle
              insert-stocks löst einen ValueError aus.
        """
        response = requests.get(
            self.source_url,
            timeout=self.request_timeout
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        table = soup.find(
            "table",
            id="insert-stocks"
        )

        if table is None:
            raise ValueError(
                "Die DAX-Aktientabelle wurde nicht gefunden."
            )

        stocks = []

        for row in table.find_all(
            "tr", attrs={"data-id": True}
        ):
            name_cell = row.find(
                "td", attrs={"data-id": "name"}
            )

            price_cell = row.find(
                "td", attrs={"data-id": "v"}
            )

            percentage_cell = row.find(
                "td", attrs={"data-id": "p"}
            )

            if (
                name_cell is None
                or price_cell is None
                or percentage_cell is None
            ):
                continue

            link = name_cell.find("a", href=True)

            if link is None:
                continue

            stocks.append({
                "traderfox_id": row["data-id"],
                "company_name": name_cell.get_text(
                    strip=True
                ),
                "price": price_cell.get_text(
                    strip=True
                ),
                "percentage": percentage_cell.get_text(
                    strip=True
                ),
                "detail_url": urljoin(
                    response.url,
                    link["href"]
                )
            })

        if not stocks:
            raise ValueError(
                "Es wurden keine Aktien gefunden."
            )

        return stocks

    def _fetch_stock_details(
        self,
        detail_url: str,
        traderfox_id: str
    ) -> dict:
        """Ruft die Stammdaten einer Aktie ab.

        Args:
            detail_url (str): Adresse der Detailseite.
            traderfox_id (str): Kennung bei TraderFox.

        Returns:
            dict: Stammdaten der angeforderten Aktie.

        Raises:
            requests.RequestException: Bei einem
                fehlgeschlagenen HTTP-Abruf.
            ValueError: Bei fehlenden Aktiendaten.

        Test:
            - Die adidas-Detailseite liefert
              für die ID 386496 den Ticker ADS.
            - Eine Seite ohne stock_update_elements
              löst einen ValueError aus.
        """
        response = requests.get(
            detail_url,
            timeout=self.request_timeout
        )

        response.raise_for_status()

        match = re.search(
            r"var\s+stock_update_elements\s*=\s*(\{)",
            response.text
        )

        if match is None:
            raise ValueError(
                "Die Aktienstammdaten wurden nicht gefunden."
            )

        data, _ = json.JSONDecoder(
            parse_float=Decimal
        ).raw_decode(
            response.text[match.start(1):]
        )

        stock = data.get(traderfox_id)

        if not isinstance(stock, dict):
            raise ValueError(
                "Die angeforderte Aktie wurde nicht gefunden."
            )

        return stock

    def _parse_decimal(self, value: str) -> Decimal:
        """Konvertiert deutsche Zahlenformate in Decimal.

        Args:
            value (str): Zu konvertierender Zahlenwert.

        Returns:
            Decimal: Konvertierter Zahlenwert.

        Raises:
            ValueError: Bei einem ungültigen oder
                nicht endlichen Zahlenwert.

        Test:
            - "177,35€" ergibt Decimal("177.35").
            - "1.234,56 €" ergibt Decimal("1234.56").
            - "-0,72 %" ergibt Decimal("-0.72").
            - "-" wird als ungültiger Wert abgelehnt.
        """
        normalized = (
            value
            .replace("€", "")
            .replace("%", "")
            .replace(".", "")
            .replace(",", ".")
        )

        normalized = "".join(normalized.split())

        if not re.fullmatch(
            r"[+-]?\d+(?:\.\d+)?",
            normalized
        ):
            raise ValueError(
                f"Ungültiger Zahlenwert: {value}"
            )

        result = Decimal(normalized)

        if not result.is_finite():
            raise ValueError(
                "Der Zahlenwert muss endlich sein."
            )

        return result

    def _calculate_previous_close(
        self,
        current_price: Decimal,
        percentage: Decimal
    ) -> Decimal:
        """Berechnet den ungefähren vorherigen Schlusskurs.

        Args:
            current_price (Decimal): Aktueller Kurs.
            percentage (Decimal): Kursveränderung in Prozent.

        Returns:
            Decimal: Geschätzter Schlusskurs in Euro.

        Raises:
            ValueError: Bei einem ungültigen Kurs
                oder einer unzulässigen Kursveränderung.

        Test:
            - Bei 177.35 Euro und 0.23 Prozent
              ergibt sich ungefähr 176.94 Euro.
            - Bei 110 Euro und 10 Prozent
              ergibt sich 100.00 Euro.
            - Bei 90 Euro und -10 Prozent
              ergibt sich 100.00 Euro.
            - Eine Kursveränderung von -100 Prozent
              wird abgelehnt.
        """
        if (
            not current_price.is_finite()
            or current_price <= 0
        ):
            raise ValueError(
                "Der aktuelle Aktienkurs ist ungültig."
            )

        if (
            not percentage.is_finite()
            or percentage <= Decimal("-100")
        ):
            raise ValueError(
                "Die Kursveränderung ist ungültig."
            )

        previous_close = current_price / (
            Decimal("1")
            + percentage / Decimal("100")
        )

        result = previous_close.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

        if result <= 0:
            raise ValueError(
                "Der berechnete Schlusskurs ist ungültig."
            )

        return result

    def _parse_stock_data(
        self,
        raw_data: dict
    ) -> dict:
        """Bereitet die abgerufenen Aktieninformationen auf.

        Args:
            raw_data (dict): Rohdaten einer Aktie
                einschließlich ihrer Stammdaten.

        Returns:
            dict: Aufbereitete Aktieninformationen.

        Test:
            - Ein Kurs von "177,35€" wird in
              Decimal("177.35") umgewandelt.
            - Ein Kurs von "177,475€" wird auf
              Decimal("177.48") gerundet.
            - Fehlende Dividendeninformationen
              werden als None übernommen.
        """
        current_price = self._parse_decimal(
            raw_data["price"]
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

        percentage = self._parse_decimal(
            raw_data["percentage"]
        )

        previous_close = self._calculate_previous_close(
            current_price,
            percentage
        )

        stock_data = {
            "company_name": raw_data[
                "company_name"
            ].strip(),

            "ticker": raw_data[
                "ticker"
            ].strip().upper(),

            "currency": raw_data["currency"],

            "current_price": current_price,

            "previous_close": previous_close,

            "annual_dividend": None,

            "dividend_frequency": None
        }

        return stock_data

    def _validate_stock_data(
        self,
        stock_data: dict
    ) -> None:
        """Überprüft die aufbereiteten Aktieninformationen.

        Args:
            stock_data (dict): Aufbereitete Aktiendaten.

        Raises:
            ValueError: Bei ungültigen Aktieninformationen.
            OverflowError: Bei zu großen Geldbeträgen.

        Test:
            - Gültige adidas-Aktiendaten werden akzeptiert.
            - Ein negativer Aktienkurs wird abgelehnt.
            - Ein leerer Ticker wird abgelehnt.
            - Eine andere Währung als EUR wird abgelehnt.
            - Eine unbekannte Dividende mit dem Wert
              None wird akzeptiert.
        """
        if not stock_data["company_name"].strip():
            raise ValueError(
                "Der Unternehmensname fehlt."
            )

        if not stock_data["ticker"].strip():
            raise ValueError(
                "Der Ticker fehlt."
            )

        if stock_data["currency"] != "EUR":
            raise ValueError(
                "Die Aktienwährung muss EUR sein."
            )

        maximum_amount = Decimal(
            "92233720368547758.07"
        )

        for field in [
            "current_price",
            "previous_close",
            "annual_dividend"
        ]:
            amount = stock_data[field]

            if (
                field == "annual_dividend"
                and amount is None
            ):
                continue

            if (
                not isinstance(amount, Decimal)
                or not amount.is_finite()
            ):
                raise ValueError(
                    f"Ungültiger Geldbetrag: {field}"
                )

            if amount < 0:
                raise ValueError(
                    f"Negativer Geldbetrag: {field}"
                )

            if (
                field != "annual_dividend"
                and amount == 0
            ):
                raise ValueError(
                    f"Der Kurs muss positiv sein: {field}"
                )

            if amount > maximum_amount:
                raise OverflowError(
                    f"Geldbetrag zu groß: {field}"
                )

            numerator, denominator = (
                amount.as_integer_ratio()
            )

            if (numerator * 100) % denominator != 0:
                raise ValueError(
                    f"Zu viele Nachkommastellen: {field}"
                )


    def _save_stock_data(
        self,
        stock_data: dict
    ) -> Stock:
        """Erstellt oder aktualisiert einen Aktiendatensatz.

        Args:
            stock_data (dict): Aufbereitete Aktiendaten.

        Returns:
            Stock: Gespeichertes Aktienobjekt.

        Test:
            - Eine bisher unbekannte Aktie wird
              neu angelegt.
            - Eine bereits vorhandene Aktie wird
              aktualisiert und behält ihre stock_id.
            - Fehlende Dividendeninformationen
              überschreiben keine vorhandenen Werte.
            - Ungültige Aktiendaten werden nicht
              gespeichert.
        """
        self._validate_stock_data(stock_data)

        statement = select(Stock).where(
            Stock.ticker == stock_data["ticker"]
        )

        stock = self.db.execute(
            statement
        ).scalar_one_or_none()

        if stock is None:
            stock = Stock(
                company_name=stock_data["company_name"],
                ticker=stock_data["ticker"]
            )

            self.db.add(stock)

        stock.company_name = stock_data["company_name"]

        stock.current_price = stock_data["current_price"]

        stock.previous_close = stock_data["previous_close"]

        stock.last_updated = datetime.now(
            timezone.utc
        ).replace(tzinfo=None)

        stock.price_update_successful = True

        self.db.flush()

        return stock

    def update_stock_data(self) -> None:
        """Aktualisiert die allgemeinen Aktienkurse.

        Ruft die DAX-Übersicht ab, ordnet die
        Stammdaten zu und speichert gültige Kurse.

        Die dauerhafte Speicherung erfolgt durch
        die aufrufende Hintergrundaufgabe.

        Test:
            - Gültige Rohdaten mit bekannten
              Stammdaten werden gespeichert.
            - Ungültige Kursdaten überschreiben
              keine zuletzt gespeicherten Kurse.
            - Aktien ohne bekannte Stammdaten
              werden übersprungen.
            - Bei einem fehlgeschlagenen Abruf
              werden vorhandene Kurse als nicht
              erfolgreich aktualisiert markiert.
        """
        metadata = CONFIG["stock_metadata"]

        try:
            raw_stocks = self._fetch_stock_data()

        except (requests.RequestException, ValueError):
            logger.exception(
                "Die Aktienübersicht konnte nicht "
                "abgerufen werden."
            )

            for stock in self.get_all_stocks():
                stock.price_update_successful = False

            self.db.flush()
            return

        successful_tickers = set()

        for raw_data in raw_stocks:
            traderfox_id = raw_data["traderfox_id"]

            stock_metadata = metadata.get(
                traderfox_id
            )

            if stock_metadata is None:
                logger.warning(
                    "Keine Stammdaten für TraderFox-ID %s",
                    traderfox_id
                )
                continue

            ticker = stock_metadata["ticker"]

            try:
                combined_data = {
                    **raw_data,
                    **stock_metadata
                }

                stock_data = self._parse_stock_data(
                    combined_data
                )

                with self.db.begin_nested():
                    stock = self._save_stock_data(
                        stock_data
                    )

                successful_tickers.add(stock.ticker)

            except (
                ValueError,
                KeyError,
                TypeError,
                ArithmeticError,
                SQLAlchemyError
            ):
                logger.exception(
                    "Aktualisierung von %s fehlgeschlagen.",
                    ticker
                )

                self._mark_price_update_failed(
                    ticker
                )

        for stock in self.get_all_stocks():
            if stock.ticker not in successful_tickers:
                stock.price_update_successful = False

        self.db.flush()

    def get_all_stocks(self) -> list[Stock]:
        """Gibt alle gespeicherten Aktien zurück.

        Returns:
            list[Stock]: Alphabetisch nach
                Unternehmensnamen sortierte Aktien.

        Test:
            - Eine leere Aktientabelle liefert
              eine leere Liste.
            - Mehrere gespeicherte Aktien werden
              alphabetisch sortiert zurückgegeben.
        """
        statement = select(Stock).order_by(
            Stock.company_name
        )

        return list(
            self.db.scalars(statement).all()
        )

    def get_stock(
        self,
        stock_id: int
    ) -> Stock:
        """Gibt eine bestimmte Aktie zurück.

        Args:
            stock_id (int): Interne Aktien-ID.

        Returns:
            Stock: Gefundene Aktie.

        Raises:
            LookupError: Wenn die Aktie nicht existiert.

        Test:
            - Eine vorhandene stock_id liefert
              das zugehörige Aktienobjekt.
            - Eine nicht vorhandene stock_id
              löst einen LookupError aus.
        """
        stock = self.db.get(
            Stock,
            stock_id
        )

        if stock is None:
            raise LookupError(
                "Die Aktie wurde nicht gefunden."
            )

        return stock

    def _mark_price_update_failed(
        self,
        ticker: str
    ) -> None:
        """Kennzeichnet einen fehlgeschlagenen Kursabruf.

        Args:
            ticker (str): Aktienkürzel.

        Test:
            - Eine vorhandene Aktie erhält den
              Status price_update_successful False.
            - Der zuletzt gespeicherte Aktienkurs
              und der Aktualisierungszeitpunkt
              bleiben unverändert.
            - Ein unbekannter Ticker verursacht
              keinen Fehler und keinen neuen Eintrag.
        """
        statement = select(Stock).where(
            Stock.ticker == ticker
        )

        stock = self.db.execute(
            statement
        ).scalar_one_or_none()

        if stock is not None:
            stock.price_update_successful = False


    def calculate_price_change(
        self,
        stock_id: int
    ) -> Decimal | None:
        """Berechnet die absolute Kursveränderung.

        Args:
            stock_id (int): Interne Aktien-ID.

        Returns:
            Decimal | None: Kursveränderung in Euro
                oder None bei fehlenden Kursdaten.

        Test:
            - Ein aktueller Kurs von 110 Euro und
              ein Schlusskurs von 100 Euro ergeben
              eine Kursveränderung von 10 Euro.
            - Ein aktueller Kurs von 90 Euro und
              ein Schlusskurs von 100 Euro ergeben
              eine Kursveränderung von -10 Euro.
            - Ein fehlender Schlusskurs ergibt None.
        """
        stock = self.get_stock(stock_id)

        if (
            stock.current_price is None
            or stock.previous_close is None
        ):
            return None

        return (
            stock.current_price
            - stock.previous_close
        )

    def calculate_price_change_percentage(
        self,
        stock_id: int
    ) -> Decimal | None:
        """Berechnet die prozentuale Kursveränderung.

        Args:
            stock_id (int): Interne Aktien-ID.

        Returns:
            Decimal | None: Kursveränderung in Prozent
                oder None bei fehlenden Kursdaten.

        Test:
            - Ein aktueller Kurs von 110 Euro und
              ein Schlusskurs von 100 Euro ergeben 10 %.
            - Ein aktueller Kurs von 90 Euro und
              ein Schlusskurs von 100 Euro ergeben -10 %.
            - Ein fehlender Schlusskurs ergibt None.
        """
        stock = self.get_stock(stock_id)

        if (
            stock.current_price is None
            or stock.previous_close is None
            or stock.previous_close <= 0
        ):
            return None

        return (
            (stock.current_price - stock.previous_close)
            / stock.previous_close
            * Decimal("100")
        )

    def calculate_dividend_yield(
        self,
        stock_id: int
    ) -> Decimal | None:
        """Berechnet die jährliche Dividendenrendite.

        Args:
            stock_id (int): Interne Aktien-ID.

        Returns:
            Decimal | None: Dividendenrendite in Prozent
                oder None bei fehlenden Informationen.

        Test:
            - Eine jährliche Dividende von 5 Euro
              und ein Kurs von 100 Euro ergeben 5 %.
            - Eine jährliche Dividende von 0 Euro
              ergibt eine Dividendenrendite von 0 %.
            - Eine unbekannte Dividende ergibt None.
            - Ein fehlender Aktienkurs ergibt None.
        """
        stock = self.get_stock(stock_id)

        if (
            stock.current_price is None
            or stock.current_price <= 0
            or stock.annual_dividend is None
        ):
            return None

        return (
            stock.annual_dividend
            / stock.current_price
            * Decimal("100")
        )

    def is_stock_data_current(
        self,
        stock_id: int
    ) -> bool:
        """Überprüft die Aktualität der gespeicherten Kurse.

        Args:
            stock_id (int): Interne Aktien-ID.

        Returns:
            bool: True bei erfolgreich und ausreichend
                kürzlich aktualisierten Kursdaten.

        Test:
            - Ein erfolgreicher Abruf vor 10 Sekunden
              wird bei einer maximalen Dauer von
              60 Sekunden als aktuell bewertet.
            - Ein Abruf vor 120 Sekunden wird
              als nicht aktuell bewertet.
            - Ein fehlgeschlagener Abruf ergibt False.
            - Ein fehlender Aktualisierungszeitpunkt
              ergibt False.
        """
        stock = self.get_stock(stock_id)

        if (
            not stock.price_update_successful
            or stock.current_price is None
            or stock.current_price <= 0
            or stock.last_updated is None
        ):
            return False

        now = datetime.now(
            timezone.utc
        ).replace(tzinfo=None)

        age = (
            now - stock.last_updated
        ).total_seconds()

        return (
            0 <= age <= CONFIG["max_price_age"]
        )

    def _history_entry_exists(
        self,
        stock_id: int,
        scheduled_at: datetime
    ) -> bool:
        """Überprüft, ob ein historischer Eintrag existiert.

        Args:
            stock_id (int): Interne Aktien-ID.
            scheduled_at (datetime): Geplanter
                Speicherzeitpunkt in UTC.

        Returns:
            bool: True, wenn der Eintrag existiert.

        Test:
            - Ein vorhandener Eintrag für eine Aktie
              und einen Speicherzeitpunkt ergibt True.
            - Ein bisher nicht verwendeter
              Speicherzeitpunkt ergibt False.
        """
        statement = select(
            StockPriceHistory.history_id
        ).where(
            StockPriceHistory.stock_id == stock_id,
            StockPriceHistory.scheduled_at == scheduled_at
        )

        result = self.db.execute(
            statement
        ).scalar_one_or_none()

        return result is not None

    def _create_history_entry(
        self,
        stock: Stock,
        scheduled_at: datetime
    ) -> StockPriceHistory:
        """Erstellt einen historischen Aktienkurseintrag.

        Args:
            stock (Stock): Zu speichernde Aktie.
            scheduled_at (datetime): Geplanter
                Speicherzeitpunkt in UTC.

        Returns:
            StockPriceHistory: Erstellter Kurseintrag.

        Raises:
            ValueError: Bei fehlendem oder
                ungültigem Aktienkurs.

        Test:
            - Eine Aktie mit einem Kurs von 100 Euro
              erzeugt einen Eintrag mit 100 Euro.
            - Eine Aktie ohne gültigen Kurs
              löst einen ValueError aus.
        """
        if (
            stock.current_price is None
            or stock.current_price <= 0
        ):
            raise ValueError(
                "Es liegt kein gültiger Aktienkurs vor."
            )

        history_entry = StockPriceHistory(
            stock_id=stock.stock_id,
            price=stock.current_price,
            scheduled_at=scheduled_at,
            recorded_at=datetime.now(
                timezone.utc
            ).replace(tzinfo=None)
        )

        self.db.add(history_entry)
        self.db.flush()

        return history_entry

    def save_stock_price_history(
        self,
        scheduled_at: datetime
    ) -> None:
        """Speichert die historischen Aktienkurse.

        Args:
            scheduled_at (datetime): Geplanter
                Speicherzeitpunkt in UTC ohne tzinfo.

        Test:
            - Eine Aktie mit aktuellen Kursdaten
              erhält einen historischen Eintrag.
            - Ein erneuter Aufruf mit demselben
              Speicherzeitpunkt erzeugt keinen
              zusätzlichen Eintrag.
            - Eine Aktie mit veralteten Kursdaten
              erhält keinen historischen Eintrag.
        """
        if scheduled_at.tzinfo is not None:
            scheduled_at = scheduled_at.astimezone(
                timezone.utc
            ).replace(tzinfo=None)

        now = datetime.now(
            timezone.utc
        ).replace(tzinfo=None)

        if scheduled_at > now:
            raise ValueError(
                "Der Speicherzeitpunkt liegt in der Zukunft."
            )

        for stock in self.get_all_stocks():

            if not self.is_stock_data_current(
                stock.stock_id
            ):
                continue

            if self._history_entry_exists(
                stock.stock_id,
                scheduled_at
            ):
                continue

            self._create_history_entry(
                stock,
                scheduled_at
            )

    def get_stock_price_history(
        self,
        stock_id: int,
        start_date: datetime,
        end_date: datetime
    ) -> list[StockPriceHistory]:
        """Gibt historische Kurse eines Zeitraums zurück.

        Args:
            stock_id (int): Interne Aktien-ID.
            start_date (datetime): Beginn des Zeitraums
                in UTC.
            end_date (datetime): Ende des Zeitraums
                in UTC.

        Returns:
            list[StockPriceHistory]: Chronologisch
                sortierte historische Kurse.

        Raises:
            ValueError: Bei einem ungültigen Zeitraum.
            LookupError: Bei einer unbekannten Aktie.

        Test:
            - Drei vorhandene Kurseinträge innerhalb
              des Zeitraums werden chronologisch
              zurückgegeben.
            - Ein Zeitraum ohne Einträge ergibt
              eine leere Liste.
            - Ein Startdatum nach dem Enddatum
              löst einen ValueError aus.
        """
        self.get_stock(stock_id)

        if start_date.tzinfo is not None:
            start_date = start_date.astimezone(
                timezone.utc
            ).replace(tzinfo=None)

        if end_date.tzinfo is not None:
            end_date = end_date.astimezone(
                timezone.utc
            ).replace(tzinfo=None)

        if start_date > end_date:
            raise ValueError(
                "Der ausgewählte Zeitraum ist ungültig."
            )

        statement = select(
            StockPriceHistory
        ).where(
            StockPriceHistory.stock_id == stock_id,
            StockPriceHistory.recorded_at >= start_date,
            StockPriceHistory.recorded_at <= end_date
        ).order_by(
            StockPriceHistory.recorded_at,
            StockPriceHistory.history_id
        )

        return list(
            self.db.scalars(statement).all()
        )

    def calculate_historical_performance(
        self,
        stock_id: int,
        start_date: datetime,
        end_date: datetime
    ) -> list[tuple[datetime, Decimal]]:
        """Berechnet die historische Kursentwicklung.

        Args:
            stock_id (int): Interne Aktien-ID.
            start_date (datetime): Beginn des Zeitraums.
            end_date (datetime): Ende des Zeitraums.

        Returns:
            list[tuple[datetime, Decimal]]:
                Erfassungszeitpunkte und prozentuale
                Kursveränderungen.

        Test:
            - Die Kursfolge 100, 110 und 90 Euro
              ergibt 0, 10 und -10 Prozent.
            - Ein Zeitraum ohne historische Kurse
              ergibt eine leere Liste.
            - Ein einzelner historischer Kurs
              ergibt eine Performance von 0 Prozent.
        """
        history = self.get_stock_price_history(
            stock_id,
            start_date,
            end_date
        )

        if not history:
            return []

        initial_price = history[0].price

        performance = []

        for entry in history:
            percentage = (
                (entry.price - initial_price)
                / initial_price
                * Decimal("100")
            )

            performance.append((
                entry.recorded_at,
                percentage
            ))

        return performance

    def _fetch_stock_price(
        self,
        ticker: str
    ) -> Decimal:
        """Ruft den Kurs einer bestimmten Aktie ab.

        Args:
            ticker (str): Aktienkürzel.

        Returns:
            Decimal: Validierter Aktienkurs in Euro.

        Raises:
            LookupError: Bei fehlenden Stammdaten.
            ValueError: Bei ungültigen oder veralteten
                Kursinformationen.

        Test:
            - Ein gültiger und aktueller Kurs von
              177.35 Euro wird zurückgegeben.
            - Ein unbekannter Ticker löst einen
              LookupError aus.
            - Ein veralteter Kurszeitpunkt wird
              abgelehnt.
            - Eine abweichende Währung wird
              abgelehnt.
        """
        matches = [
            (traderfox_id, metadata)
            for traderfox_id, metadata
            in CONFIG["stock_metadata"].items()
            if metadata["ticker"] == ticker
        ]

        if len(matches) != 1:
            raise LookupError(
                "Keine eindeutigen Stammdaten vorhanden."
            )

        traderfox_id, metadata = matches[0]

        details = self._fetch_stock_details(
            metadata["detail_url"],
            traderfox_id
        )

        if details.get("symbol") != ticker:
            raise ValueError(
                "Das Aktienkürzel stimmt nicht überein."
            )

        if details.get("currency") != "EUR":
            raise ValueError(
                "Die Aktienwährung muss EUR sein."
            )

        price = Decimal(str(details["v"]))

        if not price.is_finite() or price <= 0:
            raise ValueError(
                "Der Aktienkurs ist ungültig."
            )

        timestamp = details["t"]

        if (
            isinstance(timestamp, bool)
            or not isinstance(timestamp, int)
        ):
            raise ValueError(
                "Der Kurszeitpunkt ist ungültig."
            )

        quote_time = datetime.fromtimestamp(
            timestamp,
            tz=timezone.utc
        )

        now = datetime.now(timezone.utc)

        age = (now - quote_time).total_seconds()

        if not 0 <= age <= CONFIG["max_price_age"]:
            raise ValueError(
                "Der bereitgestellte Aktienkurs "
                "ist nicht ausreichend aktuell."
            )

        price = price.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

        if price <= 0:
            raise ValueError(
                "Der gerundete Aktienkurs ist ungültig."
            )

        if price > Decimal("92233720368547758.07"):
            raise OverflowError(
                "Der Aktienkurs ist zu groß."
            )

        return price

    def refresh_stock_price(
        self,
        stock_id: int
    ) -> Decimal:
        """Aktualisiert den Kurs einer bestimmten Aktie.

        Args:
            stock_id (int): Interne Aktien-ID.

        Returns:
            Decimal: Neu abgerufener Aktienkurs.

        Raises:
            LookupError: Bei einer unbekannten Aktie.
            ValueError: Wenn kein gültiger und
                aktueller Kurs verfügbar ist.

        Test:
            - Ein gültiger neuer Kurs wird gespeichert
              und zurückgegeben.
            - Bei einem fehlgeschlagenen Abruf bleibt
              der vorherige Kurs erhalten.
            - Bei einem fehlgeschlagenen Abruf wird
              der Aktualisierungsstatus auf False gesetzt.
            - Eine unbekannte Aktien-ID löst einen
              LookupError aus.
        """
        stock = self.get_stock(stock_id)

        try:
            current_price = self._fetch_stock_price(
                stock.ticker
            )

        except (
            requests.RequestException,
            ValueError,
            LookupError,
            TypeError,
            ArithmeticError,
            OSError
        ) as error:
            stock.price_update_successful = False

            self.db.flush()

            logger.exception(
                "Kursabruf für %s fehlgeschlagen.",
                stock.ticker
            )

            raise ValueError(
                "Es konnte kein aktueller Aktienkurs "
                "abgerufen werden."
            ) from error

        stock.current_price = current_price

        stock.last_updated = datetime.now(
            timezone.utc
        ).replace(tzinfo=None)

        stock.price_update_successful = True

        self.db.flush()

        return current_price


    # KI-Unterstützung: Implementierungsvorschlag
    # Siehe KI-Log: KI-061.

    def _parse_dividend_yield(
        self,
        html: str
    ) -> Decimal | None:
        """Liest die neueste bekannte Dividendenrendite aus.

        TraderFox liefert je Geschäftsjahr nur eine Rendite
        in Prozent (Tabelle table-pd), keinen Eurobetrag.

        Args:
            html (str): HTML der Detailseite einer Aktie.

        Returns:
            Decimal | None: Neueste Rendite in Prozent oder
                None, wenn keine bekannt ist.

        Raises:
            ValueError: Wenn die Tabelle oder die Spalte
                Dividende nicht gefunden wird.

        Test:
            - Zeile 2025 mit 1,62% ergibt Decimal("1.62").
            - Ein "-" im neuesten Jahr wird übersprungen
              und das nächstältere Jahr verwendet.
            - Nur "-" in allen Jahren ergibt None.
            - Eine Seite ohne Tabelle löst ValueError aus.
        """
        soup = BeautifulSoup(html, "html.parser")

        table = soup.find("table", id="table-pd")

        if table is None or table.find("thead") is None:
            raise ValueError(
                "Die Dividendentabelle wurde nicht gefunden."
            )

        headers = [
            th.get_text(strip=True)
            for th in table.find("thead").find_all("th")
        ]

        if "Dividende" not in headers:
            raise ValueError(
                "Die Spalte Dividende wurde nicht gefunden."
            )

        column = headers.index("Dividende")

        for row in table.find("tbody").find_all("tr"):
            cells = row.find_all("td")

            if len(cells) <= column:
                continue

            try:
                value = self._parse_decimal(
                    cells[column].get_text(strip=True)
                )

            except ValueError:
                continue

            return value

        return None

    def _fetch_dividend_yield(
        self,
        ticker: str
    ) -> Decimal | None:
        """Ruft die Dividendenrendite einer Aktie ab.

        Args:
            ticker (str): Aktienkürzel.

        Returns:
            Decimal | None: Rendite in Prozent oder None.

        Raises:
            LookupError: Bei fehlenden Stammdaten.
            requests.RequestException: Bei Abruffehlern.
            ValueError: Bei unerwartetem Seitenaufbau.

        Test:
            - Ein bekannter Ticker liefert die Rendite.
            - Ein unbekannter Ticker löst LookupError aus.
            - Ein HTTP-Fehler löst eine RequestException aus.
        """
        matches = [
            metadata
            for metadata in CONFIG["stock_metadata"].values()
            if metadata["ticker"] == ticker
        ]

        if len(matches) != 1:
            raise LookupError(
                "Keine eindeutigen Stammdaten vorhanden."
            )

        response = requests.get(
            matches[0]["detail_url"],
            timeout=self.request_timeout
        )

        response.raise_for_status()

        return self._parse_dividend_yield(response.text)

    def update_dividend_data(self) -> None:
        """Aktualisiert die erwarteten Dividenden aller Aktien.

        Näherung: Jährliche Dividende je Aktie = neueste
        bekannte Jahresrendite (TraderFox) mal aktueller Kurs.
        Eine Rendite von mehr als MAX_PLAUSIBLE_YIELD Prozent
        gilt als Datenfehler. Der Rhythmus ist bei TraderFox
        nicht verfügbar und bleibt unbekannt. Bei Fehlern
        bleiben zuletzt gespeicherte Werte erhalten.

        Test:
            - Rendite 2 % bei 100 Euro ergibt 2.00 Euro.
            - Keine bekannte Rendite lässt den Wert unverändert.
            - Eine unplausible Rendite von 28,53 % wird
              nicht gespeichert.
            - Ein Abruffehler einer Aktie betrifft nicht
              die anderen Aktien.
            - Eine Aktie ohne Eintrag in stock_metadata (z. B.
              fiktive Testaktie) wird ohne Fehler übersprungen.
        """
        known_tickers = {
            metadata["ticker"]
            for metadata in CONFIG["stock_metadata"].values()
        }

        for stock in self.get_all_stocks():
            if stock.current_price is None:
                continue

            if stock.ticker not in known_tickers:
                logger.debug(
                    "Keine TraderFox-Stammdaten für %s, "
                    "Dividendenabruf übersprungen.",
                    stock.ticker
                )
                continue

            try:
                dividend_yield = self._fetch_dividend_yield(
                    stock.ticker
                )

            except (
                requests.RequestException,
                ValueError,
                LookupError,
                ArithmeticError
            ):
                logger.exception(
                    "Dividendenabruf für %s fehlgeschlagen.",
                    stock.ticker
                )
                continue

            if dividend_yield is None:
                continue

            if not (
                Decimal("0")
                <= dividend_yield
                <= self.MAX_PLAUSIBLE_YIELD
            ):
                logger.warning(
                    "Unplausible Dividendenrendite für %s "
                    "wird nicht gespeichert.",
                    stock.ticker
                )
                continue

            stock.annual_dividend = (
                stock.current_price
                * dividend_yield
                / Decimal("100")
            ).quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP
            )

            stock.dividend_updated = datetime.now(
                timezone.utc
            ).replace(tzinfo=None)

        self.db.flush()

    def _create_stock_metadata(
        self,
        raw_stock: dict,
        details: dict
    ) -> dict:
        """Erstellt die Stammdaten einer Aktie.

        Args:
            raw_stock (dict): Informationen aus der
                DAX-Aktienübersicht.
            details (dict): Informationen der
                zugehörigen Aktiendetailseite.

        Returns:
            dict: Aufbereitete Aktienstammdaten.

        Raises:
            ValueError: Bei fehlenden, widersprüchlichen
                oder ungültigen Stammdaten.

        Test:
            - Gültige Informationen von adidas
              ergeben ADS, EUR und die Detailseiten-URL.
            - Eine fehlende Währung wird abgelehnt.
            - Ein fehlender Ticker wird abgelehnt.
            - Eine abweichende TraderFox-ID wird
              abgelehnt.
            - Eine URL einer anderen Datenquelle
              wird abgelehnt.
        """
        traderfox_id = raw_stock.get("traderfox_id")
        ticker = details.get("symbol")
        currency = details.get("currency")
        detail_url = raw_stock.get("detail_url")

        if (
            not isinstance(traderfox_id, str)
            or not traderfox_id.isascii()
            or not traderfox_id.isdigit()
        ):
            raise ValueError(
                "Die TraderFox-ID ist ungültig."
            )

        if str(details.get("id")) != traderfox_id:
            raise ValueError(
                "Die TraderFox-IDs stimmen nicht überein."
            )

        if (
            not isinstance(ticker, str)
            or not ticker.strip()
        ):
            raise ValueError(
                "Der Ticker fehlt."
            )

        if currency != "EUR":
            raise ValueError(
                "Die Aktienwährung muss EUR sein."
            )

        url_pattern = (
            r"https://markets\.traderfox\.com/aktien/"
            + re.escape(traderfox_id)
            + r"-[a-zA-Z0-9-]+/?"
        )

        if (
            not isinstance(detail_url, str)
            or not re.fullmatch(url_pattern, detail_url)
        ):
            raise ValueError(
                "Die Detailseiten-URL ist ungültig."
            )

        return {
            "ticker": ticker.strip().upper(),
            "currency": currency,
            "detail_url": detail_url
        }

    def _build_stock_metadata(
        self,
        raw_stocks: list[dict],
        stock_details: dict
    ) -> dict:
        """Erstellt die vollständige Stammdatenzuordnung.

        Args:
            raw_stocks (list[dict]): Informationen
                aus der DAX-Aktienübersicht.
            stock_details (dict): Detailinformationen
                nach TraderFox-ID.

        Returns:
            dict: Stammdatenzuordnung für config.json.

        Raises:
            ValueError: Bei fehlenden Stammdaten
                oder doppelten Identifikatoren.

        Test:
            - Zwei gültige Aktien ergeben zwei
              Stammdateneinträge.
            - Fehlende Detailinformationen werden
              abgelehnt.
            - Doppelte TraderFox-IDs werden abgelehnt.
            - Doppelte Ticker werden abgelehnt.
            - Eine leere Aktienliste wird abgelehnt.
        """
        if not raw_stocks:
            raise ValueError(
                "Es wurden keine Aktien übergeben."
            )

        metadata = {}
        used_tickers = set()

        for raw_stock in raw_stocks:
            traderfox_id = raw_stock.get("traderfox_id")

            if traderfox_id in metadata:
                raise ValueError(
                    "Doppelte TraderFox-ID vorhanden."
                )

            details = stock_details.get(traderfox_id)

            if not isinstance(details, dict):
                raise ValueError(
                    f"Detailinformationen fehlen: "
                    f"{traderfox_id}"
                )

            stock_metadata = self._create_stock_metadata(
                raw_stock,
                details
            )

            ticker = stock_metadata["ticker"]

            if ticker in used_tickers:
                raise ValueError(
                    f"Doppelter Ticker vorhanden: {ticker}"
                )

            metadata[traderfox_id] = stock_metadata
            used_tickers.add(ticker)

        return metadata



# End of module
