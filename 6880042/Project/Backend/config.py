
""" Modulbeschreibung

    Liest die zentrale Konfigurationsdatei der Anwendung
    DividendLife ein und stellt die enthaltenen Einstellungen
    anderen Modulen zur Verfügung.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung: Implementierungsvorschlag
# Siehe KI-Log: KI-003.

import json
import os
from pathlib import Path
from decimal import Decimal


PROJECT_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_DIR / "config.json"


def load_config() -> dict:
    """Liest die zentrale JSON-Konfigurationsdatei ein.

    Returns:
        dict: Die Einstellungen der Anwendung.

    Raises:
        FileNotFoundError: Wenn die Konfigurationsdatei fehlt.
        json.JSONDecodeError: Wenn die JSON-Syntax ungültig ist.
        ValueError: Wenn die Konfiguration kein Dictionary ist.

    Test:
        - Bei einer gültigen config.json wird ein Dictionary
          mit den gespeicherten Einstellungen zurückgegeben.
        - Bei einer fehlenden config.json wird ein
          FileNotFoundError ausgelöst.
        - Bei einer ungültigen JSON-Syntax wird ein
          JSONDecodeError ausgelöst.
        - Bei einer JSON-Liste anstelle eines JSON-Objekts
          wird ein ValueError ausgelöst.
    """
    with CONFIG_PATH.open("r", encoding="utf-8") as file:
        config = json.load(file, parse_float=Decimal)

    if not isinstance(config, dict):
        raise ValueError(
            "Die Konfiguration muss ein JSON-Objekt sein."
        )

    return config


CONFIG = load_config()

# KI-Unterstützung: Implementierungsvorschlag
# Siehe KI-Log: KI-039.

def get_secret_key() -> str:
    """Liest den geheimen JWT-Schlüssel ein.

    Returns:
        str: Geheimer Schlüssel für die JWT-Signatur.

    Raises:
        RuntimeError: Wenn kein ausreichend langer
            Schlüssel konfiguriert wurde.

    Test:
        - Ein gültiger Schlüssel mit 64 Zeichen
          wird zurückgegeben.
        - Eine fehlende Umgebungsvariable
          wird abgelehnt.
        - Ein zu kurzer Schlüssel wird abgelehnt.
        - Ein Schlüssel mit Leerzeichen wird
          abgelehnt.
    """
    secret_key = os.environ.get(
        "DIVIDENDLIFE_SECRET_KEY"
    )

    if (
        secret_key is None
        or len(secret_key.encode("utf-8")) < 32
        or any(
            character.isspace()
            for character in secret_key
        )
    ):
        raise RuntimeError(
            "Der geheime JWT-Schlüssel fehlt "
            "oder ist ungültig."
        )

    return secret_key


# End of module
