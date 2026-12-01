
"""Modulbeschreibung

    Dieses Modul stellt die zentrale
    HTTP-Kommunikation zwischen Frontend
    und Backend von DividendLife bereit.

    author: Lilly Dürr
    date: 2026-11-16
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-050.

import json

from pathlib import Path
from urllib.parse import urlsplit

import requests


class APIClientError(Exception):
    """Kennzeichnet Fehler der Backend-Kommunikation."""

    def __init__(
        self,
        status_code: int,
        error_code: str,
        message: str,
        field_errors: list | None = None,
        details: dict | None = None
    ):
        """Speichert die Informationen eines API-Fehlers.

        Test:
            - Statuscode und Fehlercode bleiben erhalten.
            - Zusätzliche Fehlerdetails bleiben erhalten.
        """
        super().__init__(message)

        self.status_code = status_code
        self.error_code = error_code
        self.message = message
        self.field_errors = field_errors
        self.details = details


class APIClient:
    """Verwaltet die HTTP-Kommunikation mit dem Backend."""

    def __init__(
        self,
        base_url: str | None = None,
        request_timeout: int | None = None
    ):
        """Initialisiert den APIClient.

        Test:
            - Standardwerte werden aus config.json gelesen.
            - Individuelle Konfigurationswerte werden übernommen.
            - Ungültige URLs werden abgelehnt.
            - Negative Wartezeiten werden abgelehnt.
        """
        if base_url is None or request_timeout is None:

            config_path = (
                Path(__file__).resolve().parent.parent
                / "config.json"
            )

            with config_path.open(
                encoding="utf-8"
            ) as file:

                config = json.load(file)

            if base_url is None:

                base_url = config["backend_base_url"]

            if request_timeout is None:

                request_timeout = config[
                    "api_request_timeout"
                ]

        if not isinstance(base_url, str):

            raise ValueError(
                "Die Backend-Adresse ist ungültig."
            )

        parsed_url = urlsplit(base_url)

        if (
            parsed_url.scheme not in {"http", "https"}
            or not parsed_url.hostname
            or parsed_url.username is not None
            or parsed_url.password is not None
            or parsed_url.query
            or parsed_url.fragment
        ):

            raise ValueError(
                "Die Backend-Adresse ist ungültig."
            )

        if (
            type(request_timeout) is not int
            or request_timeout <= 0
        ):

            raise ValueError(
                "Die Wartezeit muss positiv sein."
            )

        self.base_url = base_url.rstrip("/")
        self.request_timeout = request_timeout


    def _build_headers(
        self,
        token: str | None = None
    ) -> dict:
        """Erstellt die benötigten HTTP-Header.

        Test:
            - Ohne Token wird kein Authorization-Header gesetzt.
            - Mit Token wird ein Bearer-Header gesetzt.
        """
        headers = {
            "Accept": "application/json"
        }

        if token is not None:

            headers["Authorization"] = (
                f"Bearer {token}"
            )

        return headers


    def _handle_response(
        self,
        response: requests.Response
    ) -> dict | list | None:
        """Verarbeitet eine HTTP-Antwort.

        Test:
            - HTTP 200 liefert JSON-Daten.
            - HTTP 201 liefert erstellte Daten.
            - HTTP 204 liefert None.
            - HTTP 401 erzeugt APIClientError.
            - PRICE_CHANGED-Details bleiben erhalten.
            - Ungültige JSON-Antworten werden erkannt.
        """
        status_code = response.status_code

        if status_code == 204:

            return None

        try:

            data = response.json()

        except ValueError:

            raise APIClientError(
                status_code=502,
                error_code="INVALID_BACKEND_RESPONSE",
                message=(
                    "Das Backend hat eine "
                    "ungültige Antwort geliefert."
                )
            ) from None

        if 200 <= status_code < 300:

            if not isinstance(data, (dict, list)):

                raise APIClientError(
                    status_code=502,
                    error_code="INVALID_BACKEND_RESPONSE",
                    message="Ungültiges Antwortformat."
                )

            return data

        if isinstance(data, dict):

            error_code = data.get(
                "error_code",
                "BACKEND_ERROR"
            )

            message = data.get(
                "message",
                "Die Anfrage konnte nicht verarbeitet werden."
            )

            raise APIClientError(
                status_code=status_code,
                error_code=error_code,
                message=message,
                field_errors=data.get("field_errors"),
                details=data.get("details")
            )

        raise APIClientError(
            status_code=status_code,
            error_code="BACKEND_ERROR",
            message=(
                "Die Anfrage konnte nicht "
                "verarbeitet werden."
            )
        )


    def _request(
        self,
        method: str,
        endpoint: str,
        token: str | None = None,
        params: dict | None = None,
        data: dict | None = None
    ) -> dict | list | None:
        """Sendet eine HTTP-Anfrage an das Backend.

        Test:
            - Die vollständige API-Adresse wird erstellt.
            - Anfrageparameter werden übertragen.
            - JSON-Daten werden übertragen.
            - Zeitüberschreitungen werden behandelt.
            - Verbindungsfehler werden behandelt.
            - Externe URLs werden abgelehnt.
        """
        if (
            not isinstance(endpoint, str)
            or not endpoint.startswith("/")
            or endpoint.startswith("//")
            or "\\" in endpoint
            or "?" in endpoint
            or "#" in endpoint
            or any(
                part in {".", ".."}
                for part in endpoint.split("/")
            )
        ):

            raise ValueError(
                "Der API-Endpunkt ist ungültig."
            )

        url = (
            f"{self.base_url}/api/v1"
            f"{endpoint}"
        )

        try:

            response = requests.request(
                method=method,
                url=url,
                headers=self._build_headers(token),
                params=params,
                json=data,
                timeout=self.request_timeout,
                allow_redirects=False
            )

        except requests.Timeout:

            raise APIClientError(
                status_code=504,
                error_code="BACKEND_TIMEOUT",
                message=(
                    "Das Backend antwortet nicht "
                    "innerhalb der vorgesehenen Zeit."
                )
            ) from None

        except requests.ConnectionError:

            raise APIClientError(
                status_code=503,
                error_code="BACKEND_UNAVAILABLE",
                message=(
                    "Das Backend ist momentan "
                    "nicht erreichbar."
                )
            ) from None

        except requests.RequestException:

            raise APIClientError(
                status_code=502,
                error_code="COMMUNICATION_ERROR",
                message=(
                    "Bei der Kommunikation mit "
                    "dem Backend ist ein Fehler aufgetreten."
                )
            ) from None

        if 300 <= response.status_code < 400:

            raise APIClientError(
                status_code=502,
                error_code="INVALID_BACKEND_RESPONSE",
                message="Unerwartete Weiterleitung."
            )

        return self._handle_response(response)


    def get(
        self,
        endpoint: str,
        token: str | None = None,
        params: dict | None = None
    ) -> dict | list:
        """Ruft Daten über eine GET-Anfrage ab.

        Test:
            - Eine JSON-Liste wird zurückgegeben.
            - Ein JSON-Objekt wird zurückgegeben.
            - Anfrageparameter werden weitergegeben.
        """
        result = self._request(
            method="GET",
            endpoint=endpoint,
            token=token,
            params=params
        )

        if not isinstance(result, (dict, list)):

            raise APIClientError(
                status_code=502,
                error_code="INVALID_BACKEND_RESPONSE",
                message="Die erwarteten Daten fehlen."
            )

        return result


    def post(
        self,
        endpoint: str,
        data: dict,
        token: str | None = None
    ) -> dict | None:
        """Übermittelt Daten über eine POST-Anfrage.

        Test:
            - Registrierungsdaten werden übertragen.
            - Erstellte Daten werden zurückgegeben.
            - Eine leere HTTP-204-Antwort liefert None.
        """
        result = self._request(
            method="POST",
            endpoint=endpoint,
            token=token,
            data=data
        )

        if result is not None and not isinstance(
            result, dict
        ):

            raise APIClientError(
                status_code=502,
                error_code="INVALID_BACKEND_RESPONSE",
                message="Ungültiges Antwortformat."
            )

        return result


    def put(
        self,
        endpoint: str,
        data: dict,
        token: str | None = None
    ) -> dict | None:
        """Übermittelt Änderungen über eine PUT-Anfrage.

        Test:
            - Ein geänderter Name wird übertragen.
            - Eine erfolgreiche Passwortänderung liefert None.
        """
        result = self._request(
            method="PUT",
            endpoint=endpoint,
            token=token,
            data=data
        )

        if result is not None and not isinstance(
            result, dict
        ):

            raise APIClientError(
                status_code=502,
                error_code="INVALID_BACKEND_RESPONSE",
                message="Ungültiges Antwortformat."
            )

        return result


    def delete(
        self,
        endpoint: str,
        token: str | None = None,
        data: dict | None = None
    ) -> None:
        """Löscht Daten über eine DELETE-Anfrage.

        Test:
            - Eine Ausgabe kann gelöscht werden.
            - Ein Passwort kann beim Löschen eines
              Benutzerkontos übertragen werden.
            - Eine erfolgreiche Löschung liefert None.
        """
        result = self._request(
            method="DELETE",
            endpoint=endpoint,
            token=token,
            data=data
        )

        if result is not None:

            raise APIClientError(
                status_code=502,
                error_code="INVALID_BACKEND_RESPONSE",
                message="Unerwartete Antwort beim Löschen."
            )


# End of module
