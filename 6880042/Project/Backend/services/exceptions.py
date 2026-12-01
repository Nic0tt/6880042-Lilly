
"""Modulbeschreibung

    Dieses Modul definiert fachliche
    Exceptions der Serviceklassen.

    author: Lilly Dürr
    date: 2026-11-16
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-048 und KI-049.


class UsernameExistsError(ValueError):
    """Kennzeichnet einen bereits vergebenen Benutzernamen.

    Test:
        - Die Exception kann gezielt abgefangen werden.
        - Die Exception ist weiterhin ein ValueError.
    """

    pass


class InvalidTokenError(PermissionError):
    """Kennzeichnet einen ungültigen JWT-Token.

    Test:
        - Ein manipulierter Token löst
          diese Exception aus.
        - Die Exception ist weiterhin
          ein PermissionError.
    """

    pass


class SessionExpiredError(PermissionError):
    """Kennzeichnet eine abgelaufene Benutzersitzung.

    Test:
        - Ein abgelaufener JWT-Token löst
          diese Exception aus.
        - Die Exception ist weiterhin
          ein PermissionError.
    """

    pass


class SessionInvalidError(PermissionError):
    """Kennzeichnet eine nicht mehr gültige Sitzung.

    Test:
        - Eine gelöschte Sitzung löst
          diese Exception aus.
        - Die Exception ist weiterhin
          ein PermissionError.
    """

    pass


# End of module
