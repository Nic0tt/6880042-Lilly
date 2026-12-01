
"""Modulbeschreibung

    Dieses Modul verwaltet die zeitgesteuerten
    Hintergrundaufgaben von DividendLife.

    Es koordiniert die Aktualisierung der Aktiendaten,
    die Speicherung historischer Aktienkurse und
    Portfoliowerte sowie die Bereinigung abgelaufener
    Benutzersitzungen.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-037.

import logging

from datetime import datetime, time, timezone
from threading import RLock
from zoneinfo import ZoneInfo

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from sqlalchemy import delete
from sqlalchemy.orm import sessionmaker

from Backend.config import CONFIG
from Backend.models.user_session import UserSession
from Backend.services.stock_service import StockService
from Backend.services.portfolio_service import PortfolioService


logger = logging.getLogger(__name__)


class Scheduler:
    """Verwaltet die Hintergrundaufgaben der Anwendung."""

    def __init__(
        self,
        session_factory: sessionmaker
    ) -> None:
        """Initialisiert den Scheduler.

        Args:
            session_factory (sessionmaker):
                Erstellt neue Datenbanksitzungen.

        Test:
            - Die übergebene Session-Factory wird gespeichert.
            - Das Aktualisierungsintervall beträgt 20 Sekunden.
            - Die Zeitzone entspricht Europe/Berlin.
            - Externe Datenabrufe sind standardmäßig deaktiviert.
            - Ein ungültiges Aktualisierungsintervall
              wird abgelehnt.
        """
        self.session_factory = session_factory

        self.update_interval = CONFIG["update_interval"]

        self.stock_history_times = CONFIG[
            "stock_history_times"
        ]

        self.portfolio_history_time = CONFIG[
            "portfolio_history_time"
        ]

        self.dividend_update_time = CONFIG[
            "dividend_update_time"
        ]

        self.session_cleanup_time = CONFIG[
            "session_cleanup_time"
        ]

        self.timezone = CONFIG["timezone"]

        self.local_timezone = ZoneInfo(
            self.timezone
        )

        self.external_data_updates_enabled = CONFIG.get(
            "external_data_updates_enabled",
            False
        )

        if (
            type(self.update_interval) is not int
            or self.update_interval <= 0
        ):
            raise ValueError(
                "Das Aktualisierungsintervall ist ungültig."
            )

        if type(
            self.external_data_updates_enabled
        ) is not bool:
            raise ValueError(
                "Die Einstellung für externe Datenabrufe "
                "ist ungültig."
            )

        self._job_lock = RLock()

        self.scheduler = BackgroundScheduler(
            timezone=self.local_timezone,
            job_defaults={
                "coalesce": True,
                "max_instances": 1,
                "misfire_grace_time": 60
            }
        )

    def _is_trading_time(
        self,
        current_time: datetime
    ) -> bool:
        """Überprüft das vorgesehene Handelszeitfenster.

        Args:
            current_time (datetime): Aktueller Zeitpunkt.

        Returns:
            bool: True innerhalb der Handelszeiten.

        Test:
            - Montag um 10 Uhr ergibt True.
            - Montag um 08 Uhr ergibt False.
            - Montag um 17:30 Uhr ergibt True.
            - Montag um 18 Uhr ergibt False.
            - Samstag um 12 Uhr ergibt False.
        """
        if current_time.tzinfo is None:
            raise ValueError(
                "Der Zeitpunkt benötigt eine Zeitzone."
            )

        local_time = current_time.astimezone(
            self.local_timezone
        )

        if local_time.weekday() >= 5:
            return False

        return (
            time(9, 0)
            <= local_time.time()
            <= time(17, 30)
        )


    def _register_jobs(self) -> None:
        """Registriert die zeitgesteuerten Aufgaben.

        Test:
            - Sechs Hintergrundaufgaben werden registriert.
            - Aktienkurshistorien werden werktags
              um 09:00 und 17:30 Uhr eingeplant.
            - Die Portfoliohistorie wird am Wochenende
              separat eingeplant.
            - Eine erneute Registrierung erzeugt
              keine doppelten Aufgaben.
        """
        self.scheduler.add_job(
            self._update_stock_data,
            trigger="interval",
            seconds=self.update_interval,
            id="stock_update",
            replace_existing=True
        )

        for history_time in self.stock_history_times:

            hour, minute = map(
                int,
                history_time.split(":")
            )

            self.scheduler.add_job(
                self._run_stock_history_job,
                trigger=CronTrigger(
                    day_of_week="mon-fri",
                    hour=hour,
                    minute=minute,
                    timezone=self.local_timezone
                ),
                kwargs={
                    "scheduled_at": history_time
                },
                id=f"stock_history_{history_time}",
                replace_existing=True
            )

        hour, minute = map(
            int,
            self.portfolio_history_time.split(":")
        )

        portfolio_days = (
            "sat-sun"
            if self.portfolio_history_time
            in self.stock_history_times
            else "*"
        )

        self.scheduler.add_job(
            self._save_portfolio_history,
            trigger=CronTrigger(
                day_of_week=portfolio_days,
                hour=hour,
                minute=minute,
                timezone=self.local_timezone
            ),
            id="portfolio_history",
            replace_existing=True
        )

        hour, minute = map(
            int,
            self.dividend_update_time.split(":")
        )

        self.scheduler.add_job(
            self._update_dividend_data,
            trigger=CronTrigger(
                hour=hour,
                minute=minute,
                timezone=self.local_timezone
            ),
            id="dividend_update",
            replace_existing=True
        )

        hour, minute = map(
            int,
            self.session_cleanup_time.split(":")
        )

        self.scheduler.add_job(
            self._cleanup_expired_sessions,
            trigger=CronTrigger(
                hour=hour,
                minute=minute,
                timezone=self.local_timezone
            ),
            id="session_cleanup",
            replace_existing=True
        )


    def _update_stock_data(self, force: bool = False) -> None:
        """Veranlasst die Aktualisierung der Aktienkurse.

        Args:
            force (bool): Ignoriert das Handelszeitfenster. Wird nur
                für das einmalige Erstladen beim Start verwendet.

        Test:
            - Bei deaktivierten externen Datenabrufen
              wird kein StockService aufgerufen.
            - Außerhalb der Handelszeiten erfolgt
              kein externer Abruf.
            - Mit force=True erfolgt der Abruf auch außerhalb
              der Handelszeiten.
            - Innerhalb der Handelszeiten wird die
              Aktualisierung aufgerufen.
            - Bei einem Fehler wird die Transaktion
              zurückgesetzt.
        """
        if not self.external_data_updates_enabled:
            return

        if not force and not self._is_trading_time(
            datetime.now(timezone.utc)
        ):
            return

        with self._job_lock:

            with self.session_factory() as db:

                try:
                    stock_service = StockService(db)

                    stock_service.update_stock_data()

                    db.commit()

                except Exception:
                    db.rollback()

                    logger.exception(
                        "Aktienkurse konnten nicht "
                        "aktualisiert werden."
                    )

    def _update_dividend_data(self) -> None:
        """Veranlasst die tägliche Dividendenaktualisierung.

        Test:
            - Bei deaktivierten externen Datenabrufen
              wird der StockService nicht aufgerufen.
            - Bei aktivierten Abrufen werden die Dividenden
              aktualisiert und gespeichert.
            - Bei einem Fehler wird die Transaktion
              zurückgesetzt und der Fehler protokolliert.
            - Es werden keine erfundenen Dividenden gespeichert.
        """
        if not self.external_data_updates_enabled:
            return

        with self._job_lock:

            with self.session_factory() as db:

                try:
                    StockService(db).update_dividend_data()

                    db.commit()

                except Exception:
                    db.rollback()

                    logger.exception(
                        "Die Dividenden konnten nicht "
                        "aktualisiert werden."
                    )

    def _resolve_scheduled_at(
        self,
        scheduled_at: datetime | str
    ) -> datetime:
        """Ermittelt den geplanten Speicherzeitpunkt.

        Args:
            scheduled_at (datetime | str):
                Zeitpunkt oder lokale Uhrzeit HH:MM.

        Returns:
            datetime: Geplanter Zeitpunkt in UTC
                ohne Zeitzoneninformation.

        Test:
            - Eine lokale Uhrzeit wird in UTC umgerechnet.
            - Ein UTC-Zeitpunkt bleibt unverändert.
            - Eine ungültige Uhrzeit wird abgelehnt.
        """
        if isinstance(scheduled_at, str):

            hour, minute = map(
                int,
                scheduled_at.split(":")
            )

            local_today = datetime.now(
                self.local_timezone
            ).date()

            scheduled_at = datetime.combine(
                local_today,
                time(hour, minute),
                tzinfo=self.local_timezone
            )

        elif isinstance(scheduled_at, datetime):

            if scheduled_at.tzinfo is None:
                scheduled_at = scheduled_at.replace(
                    tzinfo=timezone.utc
                )

        else:
            raise TypeError(
                "Der Speicherzeitpunkt ist ungültig."
            )

        return scheduled_at.astimezone(
            timezone.utc
        ).replace(tzinfo=None)

    def _save_stock_history(
        self,
        scheduled_at: datetime | str
    ) -> None:
        """Speichert historische Aktienkurse.

        Args:
            scheduled_at (datetime | str):
                Geplanter Speicherzeitpunkt.

        Test:
            - Ein gültiger aktueller Aktienkurs
              wird historisch gespeichert.
            - Ein veralteter Aktienkurs wird
              nicht gespeichert.
            - Doppelte Historieneinträge werden verhindert.
            - Bei einem Fehler erfolgt ein Rollback.
        """
        with self._job_lock:

            with self.session_factory() as db:

                try:
                    scheduled_time = (
                        self._resolve_scheduled_at(
                            scheduled_at
                        )
                    )

                    stock_service = StockService(db)

                    stock_service.save_stock_price_history(
                        scheduled_time
                    )

                    db.commit()

                except Exception:
                    db.rollback()

                    logger.exception(
                        "Historische Aktienkurse "
                        "konnten nicht gespeichert werden."
                    )

    def _save_portfolio_history(self) -> None:
        """Speichert die tägliche Depotentwicklung.

        Test:
            - Der PortfolioService wird aufgerufen.
            - Jeder Benutzer erhält höchstens
              einen täglichen Historieneintrag.
            - Ein leeres Portfolio kann mit
              0 Euro gespeichert werden.
            - Fehler werden protokolliert.
        """
        with self._job_lock:

            with self.session_factory() as db:

                try:
                    portfolio_service = PortfolioService(db)

                    portfolio_service.save_all_portfolio_histories()

                except Exception:
                    db.rollback()

                    logger.exception(
                        "Die tägliche Depotentwicklung "
                        "konnte nicht gespeichert werden."
                    )

    def _cleanup_expired_sessions(self) -> None:
        """Entfernt abgelaufene Benutzersitzungen.

        Test:
            - Eine abgelaufene Sitzung wird gelöscht.
            - Eine gültige Sitzung bleibt erhalten.
            - Eine Sitzung mit erreichter Ablaufzeit
              wird gelöscht.
            - Bei einem Fehler erfolgt ein Rollback.
        """
        with self._job_lock:

            with self.session_factory() as db:

                try:
                    now = datetime.now(
                        timezone.utc
                    ).replace(tzinfo=None)

                    statement = delete(
                        UserSession
                    ).where(
                        UserSession.expires_at <= now
                    )

                    result = db.execute(statement)

                    db.commit()

                    logger.info(
                        "%s abgelaufene Sitzungen gelöscht.",
                        result.rowcount
                    )

                except Exception:
                    db.rollback()

                    logger.exception(
                        "Abgelaufene Benutzersitzungen "
                        "konnten nicht gelöscht werden."
                    )


    # KI-Unterstützung: Implementierungsvorschlag
    # Siehe KI-Log: KI-038.

    def _catch_up_missed_jobs(self) -> None:
        """Holt verpasste Speicherzeitpunkte nach.

        Es werden ausschließlich Speicherzeitpunkte
        des aktuellen Tages berücksichtigt.

        Test:
            - Vor 09:00 Uhr wird keine Kurshistorie
              nachgeholt.
            - Um 14:00 Uhr wird der Speicherzeitpunkt
              09:00 Uhr berücksichtigt.
            - Nach 17:30 Uhr wird nur der letzte
              Aktienkurs-Speicherzeitpunkt berücksichtigt.
            - Am Wochenende wird keine Kurshistorie
              nachgeholt.
            - Nach 17:30 Uhr wird die tägliche
              Portfoliohistorie berücksichtigt.
        """
        with self._job_lock:

            now = datetime.now(
                self.local_timezone
            )

            if now.weekday() < 5:

                missed_times = []

                for history_time in self.stock_history_times:

                    hour, minute = map(
                        int,
                        history_time.split(":")
                    )

                    scheduled_at = datetime.combine(
                        now.date(),
                        time(hour, minute),
                        tzinfo=self.local_timezone
                    )

                    if scheduled_at <= now:
                        missed_times.append(
                            scheduled_at
                        )

                if missed_times:

                    latest_time = max(
                        missed_times
                    )

                    self._save_stock_history(
                        latest_time
                    )

            hour, minute = map(
                int,
                self.portfolio_history_time.split(":")
            )

            portfolio_time = datetime.combine(
                now.date(),
                time(hour, minute),
                tzinfo=self.local_timezone
            )

            if portfolio_time <= now:
                self._save_portfolio_history()

    def _run_stock_history_job(
        self,
        scheduled_at: str
    ) -> None:
        """Koordiniert die Aktualisierung und Speicherung.

        Args:
            scheduled_at (str):
                Vorgesehene lokale Speicherzeit HH:MM.

        Test:
            - Die Aktienaktualisierung wird vor
              der historischen Speicherung aufgerufen.
            - Um 09:00 Uhr wird nur die Kurshistorie
              gespeichert.
            - Um 17:30 Uhr wird zusätzlich die
              Portfoliohistorie gespeichert.
        """
        with self._job_lock:

            self._update_stock_data()

            self._save_stock_history(
                scheduled_at
            )

            if scheduled_at == self.portfolio_history_time:
                self._save_portfolio_history()

    def start(self) -> None:
        """Startet die Hintergrundaufgaben.

        Test:
            - Abgelaufene Sitzungen werden beim
              Start bereinigt.
            - Die Aktienaktualisierung wird vor
              dem Nachholen aufgerufen.
            - Verpasste Speicherzeitpunkte werden
              überprüft.
            - Außerhalb der Handelszeit werden die Aktien nach
              dem Nachholen einmal erzwungen geladen, damit die
              Übersicht nicht leer ist.
            - Die Dividenden werden danach einmal aktualisiert,
              damit sie nicht bis 18:00 Uhr unbekannt bleiben.
            - Die Hintergrundaufgaben werden gestartet.
            - Ein erneuter Start wird ignoriert.
        """
        if self.scheduler.running:
            return

        self._cleanup_expired_sessions()

        self._update_stock_data()

        self._catch_up_missed_jobs()

        # Erstladen erst nach dem Nachholen: Ein außerhalb der
        # Handelszeit geladener Kurs darf nicht rückwirkend als
        # Kurs eines vergangenen Speicherzeitpunkts gespeichert werden.
        if not self._is_trading_time(datetime.now(timezone.utc)):
            self._update_stock_data(force=True)

        self._update_dividend_data()

        self._register_jobs()

        self.scheduler.start()

        logger.info(
            "Der DividendLife-Scheduler wurde gestartet."
        )

    def stop(self) -> None:
        """Beendet die Hintergrundaufgaben.

        Test:
            - Ein laufender Scheduler wird beendet.
            - Ein bereits beendeter Scheduler
              verursacht keinen Fehler.
        """
        if not self.scheduler.running:
            return

        self.scheduler.shutdown(
            wait=True
        )

        logger.info(
            "Der DividendLife-Scheduler wurde beendet."
        )


# End of module
