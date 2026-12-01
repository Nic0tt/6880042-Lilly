"""Modulbeschreibung

    Zentraler Programmstart von DividendLife.
    Startet Backend (Port 8000) und Frontend (Port 8001) als
    eigenständige Prozesse, wartet auf die Betriebsbereitschaft
    des Backends und beendet beide Prozesse kontrolliert bei
    Strg+C oder einem Startfehler. Backend und Frontend können
    weiterhin separat über uvicorn gestartet werden.

    Aufruf: python main.py [--no-browser]

    Ablauf (Mermaid):

    ```mermaid
    flowchart TD
        A[python main.py] --> B{Ports frei?}
        B -- nein --> X[Meldung, Abbruch]
        B -- ja --> C[Backend starten]
        C --> D{/health ok?}
        D -- nein --> Y[Prozesse beenden]
        D -- ja --> E[Frontend starten]
        E --> F{Strg+C oder Prozessende?}
        F -- ja --> G[beide Prozesse beenden]
    ```

    author: Lilly Dürr
    date: 2026-11-27
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung: Implementierungsvorschlag
# Siehe KI-Log: KI-062.

import json
import os
import secrets
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
CONFIG_PATH = PROJECT_DIR / "config.json"

HOST = "127.0.0.1"
SECRET_KEY_VARIABLE = "DIVIDENDLIFE_SECRET_KEY"
BACKEND_START_TIMEOUT = 60
TERMINATE_TIMEOUT = 10


class StartupError(RuntimeError):
    """Beschreibt einen verständlich ausgebbaren Startfehler."""


def load_ports() -> tuple[int, int]:
    """Liest Backend- und Frontend-Port aus der config.json.

    Returns:
        tuple[int, int]: Backend-Port und Frontend-Port.

    Raises:
        StartupError: Bei fehlender oder ungültiger Konfiguration.

    Test:
        - Die Standardkonfiguration liefert (8000, 8001).
        - Eine fehlende config.json löst StartupError aus.
        - Ein Port außerhalb von 1 bis 65535 löst StartupError aus.
    """
    try:
        with CONFIG_PATH.open(encoding="utf-8") as file:
            config = json.load(file)

        backend_port = config["backend_port"]
        frontend_port = config["frontend_port"]

    except (OSError, ValueError, KeyError) as error:
        raise StartupError(
            f"Die Konfiguration {CONFIG_PATH} konnte nicht "
            f"gelesen werden: {error}"
        ) from error

    for port in (backend_port, frontend_port):
        if type(port) is not int or not 1 <= port <= 65535:
            raise StartupError(
                f"Ungültiger Port in der Konfiguration: {port!r}"
            )

    if backend_port == frontend_port:
        raise StartupError(
            "Backend und Frontend benötigen verschiedene Ports."
        )

    return backend_port, frontend_port


def is_port_free(port: int) -> bool:
    """Prüft, ob ein TCP-Port auf 127.0.0.1 frei ist.

    Args:
        port (int): Zu prüfender Port.

    Returns:
        bool: True, wenn sich keine Anwendung verbinden lässt.

    Test:
        - Ein ungenutzter Port liefert True.
        - Ein Port mit lauschendem Server liefert False.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.settimeout(1)
        return probe.connect_ex((HOST, port)) != 0


def ensure_secret_key() -> str:
    """Stellt den JWT-Schlüssel für diesen Programmlauf bereit.

    Ein bereits gesetzter, gültiger Schlüssel der Umgebung
    wird übernommen. Sonst wird für diesen Lauf ein zufälliger
    Schlüssel erzeugt und nur an die Kindprozesse vererbt. Er
    wird weder gespeichert noch ausgegeben. Folge: Nach einem
    Neustart ohne festen Schlüssel sind alte Anmeldungen ungültig.

    Returns:
        str: Quelle des Schlüssels ("Umgebung" oder "zufällig").

    Test:
        - Ein gesetzter Schlüssel mit 64 Zeichen bleibt erhalten.
        - Ohne Schlüssel wird ein Wert mit mindestens 32 Byte erzeugt.
        - Ein zu kurzer Schlüssel wird durch einen neuen ersetzt.
    """
    existing = os.environ.get(SECRET_KEY_VARIABLE, "")

    if len(existing.encode("utf-8")) >= 32 and not any(
        character.isspace() for character in existing
    ):
        return "Umgebung"

    os.environ[SECRET_KEY_VARIABLE] = secrets.token_hex(32)

    return "zufällig"


def start_process(module: str, port: int) -> subprocess.Popen:
    """Startet eine uvicorn-Anwendung als eigenen Prozess.

    Args:
        module (str): Anwendung, z. B. "Backend.main:app".
        port (int): Port der Anwendung.

    Returns:
        subprocess.Popen: Gestarteter Prozess.

    Raises:
        StartupError: Wenn der Prozess nicht gestartet werden kann.

    Test:
        - Ein gültiges Modul wird mit dem aktuellen Interpreter gestartet.
        - Ein Startfehler des Betriebssystems löst StartupError aus.
    """
    command = [
        sys.executable, "-m", "uvicorn", module,
        "--host", HOST, "--port", str(port),
    ]

    flags = (
        subprocess.CREATE_NEW_PROCESS_GROUP
        if os.name == "nt"
        else 0
    )

    try:
        return subprocess.Popen(
            command,
            cwd=PROJECT_DIR,
            creationflags=flags
        )

    except OSError as error:
        raise StartupError(
            f"{module} konnte nicht gestartet werden: {error}"
        ) from error


def wait_until_healthy(
    process: subprocess.Popen,
    url: str,
    timeout: float
) -> None:
    """Wartet, bis das Backend auf /health antwortet.

    Args:
        process (subprocess.Popen): Backend-Prozess.
        url (str): Adresse des Health-Checks.
        timeout (float): Maximale Wartezeit in Sekunden.

    Raises:
        StartupError: Wenn der Prozess endet oder die Zeit abläuft.

    Test:
        - Ein antwortendes Backend beendet die Wartezeit.
        - Ein vorzeitig beendeter Prozess löst StartupError aus.
        - Das Überschreiten der Wartezeit löst StartupError aus.
    """
    deadline = time.monotonic() + timeout

    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise StartupError(
                "Das Backend wurde unerwartet beendet "
                f"(Exit-Code {process.returncode}). Mögliche Ursachen: "
                "Port belegt oder ungültiger Schlüssel."
            )

        try:
            with urllib.request.urlopen(url, timeout=2) as response:
                if response.status == 200:
                    return

        except (urllib.error.URLError, OSError):
            pass

        time.sleep(0.5)

    raise StartupError(
        f"Das Backend war nach {timeout:.0f} Sekunden nicht bereit."
    )


def stop_process(process: subprocess.Popen | None) -> None:
    """Beendet einen eigenen Prozess kontrolliert.

    Args:
        process (subprocess.Popen | None): Zu beendender Prozess.

    Test:
        - Ein laufender Prozess wird beendet.
        - None und bereits beendete Prozesse verursachen keinen Fehler.
    """
    if process is None or process.poll() is not None:
        return

    process.terminate()

    try:
        process.wait(timeout=TERMINATE_TIMEOUT)

    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


def run(open_browser: bool) -> int:
    """Startet Backend und Frontend und überwacht beide.

    Args:
        open_browser (bool): Öffnet nach dem Start den Browser.

    Returns:
        int: 0 bei kontrolliertem Beenden, sonst 1.

    Test:
        - Bei freien Ports starten beide Prozesse.
        - Bei belegtem Port erscheint eine Meldung ohne Prozessstart.
        - Strg+C beendet beide Prozesse.
        - Endet ein Prozess, wird der andere ebenfalls beendet.
    """
    backend = frontend = None

    try:
        backend_port, frontend_port = load_ports()

        for name, port in (
            ("Backend", backend_port), ("Frontend", frontend_port)
        ):
            if not is_port_free(port):
                raise StartupError(
                    f"Port {port} ({name}) ist bereits belegt. "
                    "Beende die andere Anwendung oder ändere den Port "
                    "in der config.json. Fremde Prozesse werden "
                    "nicht automatisch beendet."
                )

        source = ensure_secret_key()
        print(f"JWT-Schlüssel: {source} (wird nicht angezeigt).")

        print(f"Starte Backend auf http://{HOST}:{backend_port} ...")
        backend = start_process("Backend.main:app", backend_port)

        wait_until_healthy(
            backend, f"http://{HOST}:{backend_port}/health",
            BACKEND_START_TIMEOUT
        )

        print(f"Starte Frontend auf http://{HOST}:{frontend_port} ...")
        frontend = start_process("Frontend.main:app", frontend_port)

        login_url = f"http://{HOST}:{frontend_port}/login"
        print(f"DividendLife läuft: {login_url}  (Beenden mit Strg+C)")

        if open_browser:
            webbrowser.open(login_url)

        while backend.poll() is None and frontend.poll() is None:
            time.sleep(1)

        print("Ein Prozess wurde beendet. Beende die Anwendung.")
        return 1

    except StartupError as error:
        print(f"Startfehler: {error}", file=sys.stderr)
        return 1

    except KeyboardInterrupt:
        print("\nBeende DividendLife ...")
        return 0

    finally:
        stop_process(frontend)
        stop_process(backend)


def install_signal_handlers() -> None:
    """Leitet Beendigungssignale in ein kontrolliertes Beenden um.

    SIGINT (Strg+C) und SIGTERM lösen KeyboardInterrupt aus,
    damit run() beide Kindprozesse beenden kann. Das gilt auch,
    wenn der Elternprozess SIGINT zuvor ignoriert hat.

    Test:
        - SIGTERM an main.py beendet Backend und Frontend.
        - SIGINT an main.py beendet Backend und Frontend.
    """
    def raise_interrupt(signum: int, frame) -> None:
        """Wandelt ein Signal in einen KeyboardInterrupt um.

        Args:
            signum (int): Signalnummer.
            frame: Aktueller Stack-Frame.

        Raises:
            KeyboardInterrupt: Immer.

        Test:
            - Der Aufruf löst KeyboardInterrupt aus.
            - Die Signalnummer verändert das Verhalten nicht.
        """
        raise KeyboardInterrupt

    for name in ("SIGINT", "SIGTERM"):
        signal.signal(getattr(signal, name), raise_interrupt)


def main() -> int:
    """Einstiegspunkt der Kommandozeile.

    Returns:
        int: Exit-Code des Programms.

    Test:
        - Ohne Argumente wird der Browser geöffnet.
        - Mit --no-browser wird er nicht geöffnet.
    """
    install_signal_handlers()

    return run("--no-browser" not in sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())

# End of module
