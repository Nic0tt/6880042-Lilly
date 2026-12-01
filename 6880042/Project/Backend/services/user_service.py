
"""Modulbeschreibung

    Dieses Modul verwaltet die Benutzerkonten
    und die Authentifizierung von DividendLife.

    Es übernimmt die Validierung der Benutzerdaten,
    das sichere Hashing von Passwörtern sowie die
    Verwaltung von Benutzersitzungen und JWTs.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung: Implementierungsvorschlag
# Siehe KI-Log: KI-034.


import re
import secrets

from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import bcrypt

from jose import JWTError, jwt

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from Backend.config import CONFIG
from Backend.models.user import User
from Backend.models.user_session import UserSession
from Backend.services.bank_service import BankService
from Backend.services.portfolio_service import PortfolioService
from Backend.services.exceptions import (
    UsernameExistsError,
    InvalidTokenError,
    SessionExpiredError,
    SessionInvalidError
)

from jose.exceptions import ExpiredSignatureError


class UserService:
    """Verwaltet Benutzerkonten und Authentifizierung."""

    def __init__(
        self,
        db: Session,
        secret_key: str
    ) -> None:
        """Initialisiert den UserService.

        Args:
            db (Session): Aktuelle Datenbanksitzung.
            secret_key (str): Geheimer JWT-Schlüssel.

        Raises:
            ValueError: Bei ungültiger Konfiguration
                oder zu kurzem geheimem Schlüssel.

        Test:
            - Die Datenbanksitzung wird gespeichert.
            - BankService und PortfolioService
              verwenden dieselbe Datenbanksitzung.
            - Die Token-Gültigkeit beträgt 60 Minuten.
            - Ein leerer oder zu kurzer Schlüssel
              wird abgelehnt.
        """
        if (
            not isinstance(secret_key, str)
            or len(secret_key.encode("utf-8")) < 32
        ):
            raise ValueError(
                "Der geheime Schlüssel muss "
                "mindestens 32 Bytes enthalten."
            )

        self.db = db

        self.bank_service = BankService(db)
        self.portfolio_service = PortfolioService(db)

        self.secret_key = secret_key

        self.token_algorithm = CONFIG["token_algorithm"]

        self.token_expire_minutes = CONFIG[
            "token_expire_minutes"
        ]

        if self.token_algorithm != "HS256":
            raise ValueError(
                "Der Token-Algorithmus ist ungültig."
            )

        if (
            type(self.token_expire_minutes) is not int
            or self.token_expire_minutes <= 0
        ):
            raise ValueError(
                "Die Token-Gültigkeitsdauer ist ungültig."
            )

    def _validate_full_name(
        self,
        full_name: str
    ) -> None:
        """Überprüft den vollständigen Namen.

        Args:
            full_name (str): Vollständiger Name.

        Raises:
            TypeError: Bei falschem Datentyp.
            ValueError: Bei ungültigem Namen.

        Test:
            - Anna Müller wird akzeptiert.
            - Anna-Lena Schmidt wird akzeptiert.
            - O'Connor wird akzeptiert.
            - Namen mit Zahlen werden abgelehnt.
            - Namen mit weniger als 2 Zeichen
              werden abgelehnt.
            - Namen mit mehr als 100 Zeichen
              werden abgelehnt.
        """
        if not isinstance(full_name, str):
            raise TypeError(
                "Der vollständige Name muss "
                "eine Zeichenkette sein."
            )

        full_name = full_name.strip()

        if not 2 <= len(full_name) <= 100:
            raise ValueError(
                "Der vollständige Name muss "
                "zwischen 2 und 100 Zeichen enthalten."
            )

        if not all(
            character.isalpha()
            or character in (" ", "-", "'", "’")
            for character in full_name
        ):
            raise ValueError(
                "Der vollständige Name enthält "
                "ungültige Zeichen."
            )

        if not any(
            character.isalpha()
            for character in full_name
        ):
            raise ValueError(
                "Der vollständige Name muss "
                "Buchstaben enthalten."
            )

    def _validate_birth_date(
        self,
        birth_date: date
    ) -> None:
        """Überprüft das Geburtsdatum.

        Args:
            birth_date (date): Geburtsdatum.

        Raises:
            TypeError: Bei falschem Datentyp.
            ValueError: Bei einem zukünftigen Datum.

        Test:
            - Der 01.01.2000 wird akzeptiert.
            - Das heutige Datum wird akzeptiert.
            - Ein zukünftiges Datum wird abgelehnt.
            - Eine Zeichenkette wird abgelehnt.
        """
        if type(birth_date) is not date:
            raise TypeError(
                "Das Geburtsdatum muss "
                "ein date-Objekt sein."
            )

        today = datetime.now(
            ZoneInfo(CONFIG["timezone"])
        ).date()

        if birth_date > today:
            raise ValueError(
                "Das Geburtsdatum darf nicht "
                "in der Zukunft liegen."
            )


    def _validate_username(
        self,
        username: str
    ) -> None:
        """Überprüft Format und Eindeutigkeit.

        Args:
            username (str): Benutzername.

        Raises:
            TypeError: Bei falschem Datentyp.
            ValueError: Bei ungültigem Benutzernamen.
            UsernameExistsError: Bei bereits
                vorhandenem Benutzernamen.

        Test:
            - Anna_123 wird akzeptiert.
            - Anna-123 wird akzeptiert.
            - Benutzernamen mit Leerzeichen
              werden abgelehnt.
            - Benutzernamen mit weniger als
              3 Zeichen werden abgelehnt.
            - Ein vorhandener Benutzername
              löst UsernameExistsError aus.
            - Anna und ANNA werden als gleicher
              Benutzername behandelt.
        """
        if not isinstance(username, str):
            raise TypeError(
                "Der Benutzername muss "
                "eine Zeichenkette sein."
            )

        if not re.fullmatch(
            r"[A-Za-z0-9_-]{3,30}",
            username
        ):
            raise ValueError(
                "Der Benutzername muss aus 3 bis "
                "30 Buchstaben, Zahlen, Unterstrichen "
                "oder Bindestrichen bestehen."
            )

        self.db.flush()

        statement = select(
            User.user_id
        ).where(
            User.username.collate("NOCASE") == username
        )

        existing_user_id = self.db.execute(
            statement
        ).scalar_one_or_none()

        if existing_user_id is not None:
            raise UsernameExistsError(
                "Der Benutzername ist bereits vergeben."
            )


    def _validate_password(
        self,
        password: str
    ) -> None:
        """Überprüft die Passwortanforderungen.

        Args:
            password (str): Zu prüfendes Passwort.

        Raises:
            TypeError: Bei falschem Datentyp.
            ValueError: Bei ungültigem Passwort.

        Test:
            - Test123! wird akzeptiert.
            - Ein zu kurzes Passwort wird abgelehnt.
            - Ein Passwort ohne Großbuchstaben
              wird abgelehnt.
            - Ein Passwort ohne Kleinbuchstaben
              wird abgelehnt.
            - Ein Passwort ohne Zahl wird abgelehnt.
            - Ein Passwort ohne Sonderzeichen
              wird abgelehnt.
            - Ein Passwort mit mehr als
              72 UTF-8-Bytes wird abgelehnt.
        """
        if not isinstance(password, str):
            raise TypeError(
                "Das Passwort muss "
                "eine Zeichenkette sein."
            )

        if len(password) < 8:
            raise ValueError(
                "Das Passwort muss mindestens "
                "8 Zeichen enthalten."
            )

        if len(password.encode("utf-8")) > 72:
            raise ValueError(
                "Das Passwort darf maximal "
                "72 UTF-8-Bytes enthalten."
            )

        if not any(
            character.isupper()
            for character in password
        ):
            raise ValueError(
                "Das Passwort muss mindestens "
                "einen Großbuchstaben enthalten."
            )

        if not any(
            character.islower()
            for character in password
        ):
            raise ValueError(
                "Das Passwort muss mindestens "
                "einen Kleinbuchstaben enthalten."
            )

        if not any(
            character.isdecimal()
            for character in password
        ):
            raise ValueError(
                "Das Passwort muss mindestens "
                "eine Zahl enthalten."
            )

        if not any(
            not character.isalnum()
            and not character.isspace()
            and character.isprintable()
            for character in password
        ):
            raise ValueError(
                "Das Passwort muss mindestens "
                "ein Sonderzeichen enthalten."
            )

    def _hash_password(
        self,
        password: str
    ) -> str:
        """Erstellt einen sicheren Passwort-Hash.

        Args:
            password (str): Passwort im Klartext.

        Returns:
            str: Passwort-Hash.

        Test:
            - Der Hash unterscheidet sich
              vom ursprünglichen Passwort.
            - Der Hash kann mit dem korrekten
              Passwort überprüft werden.
            - Zwei Hashes desselben Passworts
              unterscheiden sich durch den Salt.
            - Ein ungültiges Passwort wird abgelehnt.
        """
        self._validate_password(password)

        password_bytes = password.encode("utf-8")

        salt = bcrypt.gensalt(rounds=12)

        password_hash = bcrypt.hashpw(
            password_bytes,
            salt
        )

        return password_hash.decode("utf-8")

    def _verify_password(
        self,
        password: str,
        password_hash: str
    ) -> bool:
        """Überprüft ein Passwort anhand seines Hashs.

        Args:
            password (str): Eingegebenes Passwort.
            password_hash (str): Gespeicherter Hash.

        Returns:
            bool: True bei korrektem Passwort.

        Test:
            - Das korrekte Passwort ergibt True.
            - Ein falsches Passwort ergibt False.
            - Ein ungültiger Hash ergibt False.
            - Ein Passwort mit mehr als
              72 UTF-8-Bytes ergibt False.
        """
        if (
            not isinstance(password, str)
            or not isinstance(password_hash, str)
        ):
            return False

        try:
            password_bytes = password.encode("utf-8")

            if len(password_bytes) > 72:
                return False

            return bcrypt.checkpw(
                password_bytes,
                password_hash.encode("utf-8")
            )

        except (ValueError, TypeError):
            return False


    # KI-Unterstützung: Implementierungsvorschlag
    # Siehe KI-Log: KI-035.

    def get_user(
        self,
        user_id: int
    ) -> User:
        """Ruft einen Benutzer aus der Datenbank ab.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            User: Gefundenes Benutzerobjekt.

        Raises:
            LookupError: Wenn der Benutzer nicht existiert.

        Test:
            - Eine vorhandene Benutzer-ID liefert
              das zugehörige Benutzerobjekt.
            - Eine unbekannte Benutzer-ID wird abgelehnt.
        """
        user = self.db.get(
            User,
            user_id
        )

        if user is None:
            raise LookupError(
                "Der Benutzer wurde nicht gefunden."
            )

        return user

    def _create_session(
        self,
        user_id: int
    ) -> UserSession:
        """Erstellt eine neue Benutzersitzung.

        Args:
            user_id (int): ID des Benutzers.

        Returns:
            UserSession: Neu erstellte Sitzung.

        Test:
            - Eine Sitzung wird dem richtigen
              Benutzer zugeordnet.
            - Die Sitzung ist 60 Minuten gültig.
            - Zwei Sitzungen besitzen unterschiedliche IDs.
            - Eine unbekannte Benutzer-ID wird abgelehnt.
        """
        self.get_user(user_id)

        created_at = datetime.now(
            timezone.utc
        ).replace(tzinfo=None)

        expires_at = created_at + timedelta(
            minutes=self.token_expire_minutes
        )

        session = UserSession(
            session_id=secrets.token_urlsafe(32),
            user_id=user_id,
            created_at=created_at,
            expires_at=expires_at
        )

        self.db.add(session)
        self.db.flush()

        return session

    def _create_access_token(
        self,
        session: UserSession
    ) -> str:
        """Erstellt ein JWT für eine Benutzersitzung.

        Args:
            session (UserSession): Benutzersitzung.

        Returns:
            str: Signiertes JWT.

        Test:
            - Das JWT enthält die richtige Benutzer-ID.
            - Das JWT enthält die richtige Sitzungs-ID.
            - Die Ablaufzeit entspricht der Sitzung.
            - Das JWT kann mit dem geheimen Schlüssel
              überprüft werden.
        """
        payload = {
            "sub": str(session.user_id),
            "sid": session.session_id,
            "iat": int(
                session.created_at.replace(
                    tzinfo=timezone.utc
                ).timestamp()
            ),
            "exp": int(
                session.expires_at.replace(
                    tzinfo=timezone.utc
                ).timestamp()
            )
        }

        return jwt.encode(
            payload,
            self.secret_key,
            algorithm=self.token_algorithm
        )


    def _verify_access_token(
        self,
        access_token: str
    ) -> UserSession:
        """Überprüft einen JWT-Token und seine Sitzung.

        Args:
            access_token (str): JWT-Token.

        Returns:
            UserSession: Überprüfte Benutzersitzung.

        Raises:
            InvalidTokenError: Bei ungültigem Token.
            SessionExpiredError: Bei abgelaufener Sitzung.
            SessionInvalidError: Bei fehlender oder
                nicht übereinstimmender Sitzung.

        Test:
            - Ein gültiger Token wird akzeptiert.
            - Ein manipulierter Token wird abgelehnt.
            - Ein abgelaufener Token führt zu
              SessionExpiredError.
            - Eine gelöschte Sitzung führt zu
              SessionInvalidError.
            - Nicht übereinstimmende Sitzungsdaten
              werden abgelehnt.
        """
        if (
            not isinstance(access_token, str)
            or not access_token
        ):

            raise InvalidTokenError(
                "Der Token ist ungültig."
            )

        try:

            payload = jwt.decode(
                access_token,
                self.secret_key,
                algorithms=[
                    CONFIG["token_algorithm"]
                ],
                options={
                    "require_sub": True,
                    "require_iat": True,
                    "require_exp": True
                }
            )

        except ExpiredSignatureError:

            raise SessionExpiredError(
                "Die Sitzung ist abgelaufen."
            ) from None

        except JWTError:

            raise InvalidTokenError(
                "Der Token ist ungültig."
            ) from None

        subject = payload.get("sub")

        session_id = payload.get("sid")

        issued_at = payload.get("iat")

        expires_at = payload.get("exp")

        if (
            not isinstance(subject, str)
            or not re.fullmatch(
                r"[1-9][0-9]{0,18}",
                subject
            )
        ):

            raise InvalidTokenError(
                "Der Token enthält eine ungültige Benutzer-ID."
            )

        user_id = int(subject)

        if user_id > 2**63 - 1:

            raise InvalidTokenError(
                "Die Benutzer-ID ist ungültig."
            )

        if (
            not isinstance(session_id, str)
            or not session_id
        ):

            raise InvalidTokenError(
                "Die Sitzungs-ID ist ungültig."
            )

        if (
            type(issued_at) is not int
            or type(expires_at) is not int
            or expires_at <= issued_at
        ):

            raise InvalidTokenError(
                "Die Gültigkeitsdauer ist ungültig."
            )

        now = datetime.now(timezone.utc)

        now_timestamp = int(now.timestamp())

        if issued_at > now_timestamp:

            raise InvalidTokenError(
                "Der Token ist noch nicht gültig."
            )

        if expires_at <= now_timestamp:

            raise SessionExpiredError(
                "Die Sitzung ist abgelaufen."
            )

        statement = select(
            UserSession
        ).where(
            UserSession.session_id == session_id,
            UserSession.user_id == user_id
        ).execution_options(
            populate_existing=True
        )

        session = self.db.execute(
            statement
        ).scalar_one_or_none()

        if session is None:

            raise SessionInvalidError(
                "Die Sitzung ist nicht mehr vorhanden."
            )

        session_created_at = (
            session.created_at.replace(
                tzinfo=timezone.utc
            )
        )

        session_expires_at = (
            session.expires_at.replace(
                tzinfo=timezone.utc
            )
        )

        if session_expires_at <= now:

            raise SessionExpiredError(
                "Die Sitzung ist abgelaufen."
            )

        if (
            int(session_created_at.timestamp()) != issued_at
            or int(session_expires_at.timestamp()) != expires_at
        ):

            raise SessionInvalidError(
                "Die Sitzungsinformationen stimmen nicht überein."
            )

        return session


    def register_user(
        self,
        full_name: str,
        birth_date: date,
        username: str,
        password: str,
        password_confirmation: str
    ) -> str:
        """Registriert einen neuen Benutzer.

        Args:
            full_name (str): Vollständiger Name.
            birth_date (date): Geburtsdatum.
            username (str): Benutzername.
            password (str): Gewünschtes Passwort.
            password_confirmation (str):
                Wiederholung des Passworts.

        Returns:
            str: JWT für die automatische Anmeldung.

        Test:
            - Gültige Daten erstellen einen Benutzer
              mit 13000 Euro Startkapital.
            - Ein INITIAL-Historieneintrag mit
              0 Euro Depotwert wird erstellt.
            - Das Passwort wird ausschließlich
              als Hash gespeichert.
            - Unterschiedliche Passwörter
              werden abgelehnt.
            - Doppelte Benutzernamen werden abgelehnt.
            - Bei einem Fehler wird die gesamte
              Registrierung rückgängig gemacht.
        """
        self._validate_full_name(full_name)
        self._validate_birth_date(birth_date)
        self._validate_username(username)
        self._validate_password(password)

        if password != password_confirmation:
            raise ValueError(
                "Die Passwörter stimmen nicht überein."
            )

        password_hash = self._hash_password(
            password
        )

        with self.db.begin_nested():

            user = User(
                full_name=full_name.strip(),
                birth_date=birth_date,
                username=username,
                password_hash=password_hash,
                cash_balance=self.bank_service.initial_capital,
                starting_capital=self.bank_service.initial_capital
            )

            self.db.add(user)
            self.db.flush()

            self.bank_service.initialize_balance(
                user.user_id
            )

            history_entry = (
                self.portfolio_service.save_portfolio_history(
                    user.user_id,
                    "INITIAL"
                )
            )

            if history_entry is None:
                raise RuntimeError(
                    "Der initiale Depotwert konnte "
                    "nicht gespeichert werden."
                )

            session = self._create_session(
                user.user_id
            )

            access_token = self._create_access_token(
                session
            )

        return access_token

    def login_user(
        self,
        username: str,
        password: str
    ) -> str:
        """Meldet einen vorhandenen Benutzer an.

        Args:
            username (str): Benutzername.
            password (str): Eingegebenes Passwort.

        Returns:
            str: JWT für die neue Benutzersitzung.

        Raises:
            PermissionError: Bei ungültigen Zugangsdaten.

        Test:
            - Korrekte Zugangsdaten erstellen
              eine neue Benutzersitzung.
            - Groß- und Kleinschreibung des
              Benutzernamens wird ignoriert.
            - Ein falsches Passwort wird abgelehnt.
            - Ein unbekannter Benutzer wird abgelehnt.
            - Jede Anmeldung erhält eine eigene Sitzung.
        """
        if (
            not isinstance(username, str)
            or not isinstance(password, str)
        ):
            raise PermissionError(
                "Benutzername oder Passwort ist falsch."
            )

        statement = select(User).where(
            User.username.collate("NOCASE") == username
        ).execution_options(
            populate_existing=True
        )

        user = self.db.execute(
            statement
        ).scalar_one_or_none()

        if (
            user is None
            or not self._verify_password(
                password,
                user.password_hash
            )
        ):
            raise PermissionError(
                "Benutzername oder Passwort ist falsch."
            )

        with self.db.begin_nested():

            session = self._create_session(
                user.user_id
            )

            access_token = self._create_access_token(
                session
            )

        return access_token

    def logout_user(
        self,
        access_token: str
    ) -> None:
        """Beendet die aktuelle Benutzersitzung.

        Args:
            access_token (str): JWT der aktuellen Sitzung.

        Test:
            - Die zugehörige Sitzung wird gelöscht.
            - Das JWT ist nach dem Logout ungültig.
            - Andere Sitzungen bleiben erhalten.
            - Ein ungültiges JWT wird abgelehnt.
        """
        session = self._verify_access_token(
            access_token
        )

        self.db.delete(session)
        self.db.flush()

    def get_current_user(
        self,
        access_token: str
    ) -> User:
        """Ermittelt den authentifizierten Benutzer.

        Args:
            access_token (str): JWT des Benutzers.

        Returns:
            User: Authentifizierter Benutzer.

        Test:
            - Ein gültiges JWT liefert
              den richtigen Benutzer.
            - Ein ungültiges JWT wird abgelehnt.
            - Nach dem Logout ist kein Zugriff
              mehr mit diesem JWT möglich.
        """
        session = self._verify_access_token(
            access_token
        )

        try:
            return self.get_user(
                session.user_id
            )

        except LookupError:
            raise PermissionError(
                "Die Benutzersitzung ist ungültig."
            ) from None

    # KI-Unterstützung: Implementierungsvorschlag
    # Siehe KI-Log: KI-036.

    def update_full_name(
        self,
        user_id: int,
        full_name: str
    ) -> User:
        """Aktualisiert den vollständigen Namen.

        Args:
            user_id (int): ID des Benutzers.
            full_name (str): Neuer vollständiger Name.

        Returns:
            User: Aktualisiertes Benutzerobjekt.

        Raises:
            LookupError: Wenn der Benutzer nicht existiert.
            ValueError: Bei einem ungültigen Namen.

        Test:
            - Ein gültiger Name wird gespeichert.
            - Führende und abschließende Leerzeichen
              werden entfernt.
            - Ein Name mit Zahlen wird abgelehnt.
            - Benutzername und Geburtsdatum bleiben
              unverändert.
            - Eine unbekannte Benutzer-ID wird abgelehnt.
        """
        user = self.get_user(user_id)

        self._validate_full_name(full_name)

        user.full_name = full_name.strip()

        self.db.flush()

        return user

    def _delete_other_sessions(
        self,
        user_id: int,
        current_session_id: str
    ) -> None:
        """Löscht alle anderen Sitzungen eines Benutzers.

        Args:
            user_id (int): ID des Benutzers.
            current_session_id (str):
                ID der beizubehaltenden Sitzung.

        Test:
            - Andere Sitzungen des Benutzers
              werden gelöscht.
            - Die aktuelle Sitzung bleibt bestehen.
            - Sitzungen anderer Benutzer bleiben erhalten.
            - Wenn keine anderen Sitzungen vorhanden
              sind, tritt kein Fehler auf.
        """
        self.db.flush()

        statement = delete(
            UserSession
        ).where(
            UserSession.user_id == user_id,
            UserSession.session_id != current_session_id
        ).execution_options(
            synchronize_session="fetch"
        )

        self.db.execute(statement)
        self.db.flush()

    def change_password(
        self,
        user_id: int,
        current_password: str,
        new_password: str,
        password_confirmation: str,
        current_session_id: str
    ) -> None:
        """Ändert das Passwort eines Benutzers.

        Args:
            user_id (int): ID des Benutzers.
            current_password (str): Bisheriges Passwort.
            new_password (str): Neues Passwort.
            password_confirmation (str):
                Wiederholung des neuen Passworts.
            current_session_id (str):
                ID der aktuellen Benutzersitzung.

        Raises:
            PermissionError: Bei falschem bisherigem
                Passwort oder ungültiger Sitzung.
            ValueError: Bei ungültigem neuem Passwort
                oder abweichender Passwortbestätigung.

        Test:
            - Ein gültiges neues Passwort wird gehasht
              und gespeichert.
            - Das bisherige Passwort funktioniert
              anschließend nicht mehr.
            - Ein falsches bisheriges Passwort
              wird abgelehnt.
            - Unterschiedliche neue Passwörter
              werden abgelehnt.
            - Ein ungültiges neues Passwort
              wird abgelehnt.
            - Andere Benutzersitzungen werden gelöscht.
            - Die aktuelle Sitzung bleibt gültig.
            - Bei einem Fehler werden alle Änderungen
              rückgängig gemacht.
        """
        user = self.get_user(user_id)

        if not self._verify_password(
            current_password,
            user.password_hash
        ):
            raise PermissionError(
                "Das bisherige Passwort ist falsch."
            )

        self._validate_password(new_password)

        if new_password != password_confirmation:
            raise ValueError(
                "Die neuen Passwörter stimmen "
                "nicht überein."
            )

        now = datetime.now(
            timezone.utc
        ).replace(tzinfo=None)

        statement = select(
            UserSession
        ).where(
            UserSession.session_id == current_session_id,
            UserSession.user_id == user_id,
            UserSession.expires_at > now
        ).execution_options(
            populate_existing=True
        )

        current_session = self.db.execute(
            statement
        ).scalar_one_or_none()

        if current_session is None:
            raise PermissionError(
                "Die aktuelle Benutzersitzung "
                "ist ungültig."
            )

        new_password_hash = self._hash_password(
            new_password
        )

        with self.db.begin_nested():

            user.password_hash = new_password_hash

            self.db.flush()

            self._delete_other_sessions(
                user_id,
                current_session_id
            )

    def delete_user(
        self,
        user_id: int,
        password: str
    ) -> None:
        """Löscht ein Benutzerkonto vollständig.

        Args:
            user_id (int): ID des Benutzers.
            password (str): Aktuelles Passwort.

        Raises:
            LookupError: Wenn der Benutzer nicht existiert.
            PermissionError: Bei falschem Passwort.

        Test:
            - Ein Benutzerkonto wird bei korrektem
              Passwort vollständig gelöscht.
            - Ein falsches Passwort verhindert
              die Kontolöschung.
            - Zugehörige Depotpositionen, Transaktionen,
              Ausgaben, Portfoliohistorien und
              Benutzersitzungen werden gelöscht.
            - Allgemeine Aktieninformationen und
              historische Aktienkurse bleiben erhalten.
            - Daten anderer Benutzer bleiben erhalten.
            - Eine unbekannte Benutzer-ID wird abgelehnt.
            - Eine Kontolöschung kann vor dem
              Commit zurückgesetzt werden.
        """
        user = self.get_user(user_id)

        if not self._verify_password(
            password,
            user.password_hash
        ):
            raise PermissionError(
                "Das eingegebene Passwort ist falsch."
            )

        with self.db.begin_nested():

            self.db.delete(user)
            self.db.flush()

        self.db.expire_all()


# End of module
