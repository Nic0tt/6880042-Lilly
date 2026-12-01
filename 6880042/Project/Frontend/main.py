
"""Modulbeschreibung

    Dieses Modul stellt die eigenständige
    FastAPI-Frontend-Anwendung von DividendLife
    bereit.

    author: Lilly Dürr
    date: 2026-11-16
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-051.

import re

from pathlib import Path

from fastapi import (
    FastAPI,
    Request,
    Path as PathParameter
)

from fastapi.responses import (
    HTMLResponse,
    JSONResponse,
    RedirectResponse,
    Response
)

from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from Frontend.api_client import (
    APIClient,
    APIClientError
)


FRONTEND_DIR = Path(__file__).resolve().parent

TEMPLATE_DIR = FRONTEND_DIR / "templates"

STATIC_DIR = FRONTEND_DIR / "static"


app = FastAPI(
    title="DividendLife Frontend",
    version="1.0.0",
    docs_url=None,
    redoc_url=None,
    openapi_url=None
)


app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)


templates = Jinja2Templates(
    directory=TEMPLATE_DIR
)


api_client = APIClient()


# --------------------------------------------------
# Zulässige Datenrouten
# --------------------------------------------------

DATA_ROUTES = {
    "auth/register": {"POST"},
    "auth/login": {"POST"},
    "auth/logout": {"POST"},

    "users/me": {"GET", "DELETE"},
    "users/me/name": {"PUT"},
    "users/me/password": {"PUT"},

    "dashboard": {"GET"},

    "stocks": {"GET"},

    "portfolio": {"GET"},
    "portfolio/history": {"GET"},
    "portfolio/positions": {"GET"},
    "portfolio/transactions": {"GET"},
    "portfolio/dividends": {"GET"},
    "portfolio/buy": {"POST"},
    "portfolio/sell": {"POST"},

    "expenses": {"GET", "POST"}
}


DYNAMIC_DATA_ROUTES = [
    (r"stocks/[1-9][0-9]*", {"GET"}),

    (
        r"stocks/[1-9][0-9]*/history",
        {"GET"}
    ),

    (
        r"portfolio/buy/[1-9][0-9]*",
        {"GET"}
    ),

    (
        r"portfolio/sell/[1-9][0-9]*",
        {"GET"}
    ),

    (
        r"expenses/[1-9][0-9]*",
        {"PUT", "DELETE"}
    )
]


# --------------------------------------------------
# Gemeinsame Hilfsfunktionen
# --------------------------------------------------

def render_page(
    request: Request,
    template_name: str,
    page_title: str,
    active_page: str,
    requires_auth: bool = True,
    **context
) -> HTMLResponse:
    """Erstellt eine HTML-Seite.

    Test:
        - Eine vorhandene Vorlage wird geladen.
        - Eine fehlende Vorlage verwendet
          vorläufig placeholder.html.
        - Seitentitel und Navigationsbereich
          werden an Jinja2 übergeben.
    """
    selected_template = template_name

    if not (
        TEMPLATE_DIR / template_name
    ).is_file():

        selected_template = "placeholder.html"

    return templates.TemplateResponse(
        request=request,
        name=selected_template,

        context={
            "page_title": page_title,
            "active_page": active_page,
            "requires_auth": requires_auth,
            "template_name": template_name,
            **context
        },

        headers={
            "Cache-Control": "no-store"
        }
    )


def get_allowed_methods(
    endpoint: str
) -> set[str]:
    """Ermittelt erlaubte HTTP-Methoden.

    Test:
        - dashboard erlaubt GET.
        - portfolio/buy erlaubt POST.
        - expenses/1 erlaubt PUT und DELETE.
        - Unbekannte Endpunkte werden abgelehnt.
    """
    if endpoint in DATA_ROUTES:

        return DATA_ROUTES[endpoint]

    for pattern, methods in DYNAMIC_DATA_ROUTES:

        if re.fullmatch(pattern, endpoint):

            return methods

    return set()


def get_bearer_token(
    request: Request
) -> str | None:
    """Liest den Bearer-Token einer Browseranfrage.

    Test:
        - Ein Bearer-Token wird zurückgegeben.
        - Ein fehlender Header liefert None.
        - Ein falsches Schema liefert None.
    """
    authorization = request.headers.get(
        "Authorization",
        ""
    )

    parts = authorization.split()

    if (
        len(parts) != 2
        or parts[0].lower() != "bearer"
    ):

        return None

    return parts[1]


def create_error_response(
    status_code: int,
    error_code: str,
    message: str,
    field_errors: list | None = None,
    details: dict | None = None
) -> JSONResponse:
    """Erstellt eine einheitliche Fehlerantwort.

    Test:
        - Statuscode und Fehlercode bleiben erhalten.
        - Zusätzliche Fehlerdetails bleiben erhalten.
        - HTTP 401 enthält den Bearer-Header.
    """
    headers = {
        "Cache-Control": "no-store"
    }

    if status_code == 401:

        headers["WWW-Authenticate"] = "Bearer"

    return JSONResponse(
        status_code=status_code,

        content={
            "error_code": error_code,
            "message": message,
            "field_errors": field_errors,
            "details": details
        },

        headers=headers
    )


async def read_json_body(
    request: Request
) -> dict:
    """Liest ein JSON-Objekt aus einer Anfrage.

    Test:
        - Ein JSON-Objekt wird übernommen.
        - Ein leerer Body liefert ein leeres Objekt.
        - Ungültiges JSON wird abgelehnt.
        - JSON-Listen werden abgelehnt.
    """
    body = await request.body()

    if not body:

        return {}

    try:

        data = await request.json()

    except ValueError:

        raise APIClientError(
            status_code=400,
            error_code="INVALID_REQUEST",
            message="Die Anfrage enthält ungültiges JSON."
        ) from None

    if not isinstance(data, dict):

        raise APIClientError(
            status_code=400,
            error_code="INVALID_REQUEST",
            message="Ein JSON-Objekt wird erwartet."
        )

    return data


# --------------------------------------------------
# Seitenrouten
# --------------------------------------------------

@app.get("/", response_class=HTMLResponse)
def index():
    """Leitet zur Anmeldeseite weiter.

    Test:
        - Der Aufruf liefert HTTP 303.
        - Das Weiterleitungsziel lautet /login.
    """
    return RedirectResponse(
        url="/login",
        status_code=303
    )


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    """Stellt die Anmeldeseite bereit.

    Test:
        - Die Seite liefert HTTP 200.
        - Die Seite benötigt keine Anmeldung.
    """
    return render_page(
        request,
        "login.html",
        "Anmeldung",
        "login",
        requires_auth=False
    )


@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    """Stellt die Registrierungsseite bereit.

    Test:
        - Die Seite liefert HTTP 200.
        - Die Registrierung benötigt keinen Token.
    """
    return render_page(
        request,
        "register.html",
        "Registrierung",
        "register",
        requires_auth=False
    )


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard_page(request: Request):
    """Stellt das Dashboard bereit.

    Test:
        - Die Dashboard-Vorlage wird geladen.
        - Die Seite wird als geschützt gekennzeichnet.
    """
    return render_page(
        request,
        "dashboard.html",
        "Dashboard",
        "dashboard"
    )


@app.get("/stocks", response_class=HTMLResponse)
def stocks_page(request: Request):
    """Stellt die Aktienübersicht bereit.

    Test:
        - Die Aktienübersicht ist erreichbar.
        - stocks wird als aktiver Bereich gesetzt.
    """
    return render_page(
        request,
        "stocks.html",
        "Aktienübersicht",
        "stocks"
    )


@app.get(
    "/stocks/{stock_id}/buy",
    response_class=HTMLResponse
)
def buy_page(
    request: Request,

    stock_id: int = PathParameter(
        gt=0,
        le=2**63 - 1
    )
):
    """Stellt die Aktienkaufseite bereit.

    Test:
        - Eine positive Aktien-ID wird übernommen.
        - Eine negative Aktien-ID wird abgelehnt.
    """
    return render_page(
        request,
        "buy.html",
        "Aktien kaufen",
        "stocks",
        stock_id=stock_id
    )


@app.get("/portfolio", response_class=HTMLResponse)
def portfolio_page(request: Request):
    """Stellt die Portfolioübersicht bereit.

    Test:
        - Die Portfolioübersicht ist erreichbar.
        - portfolio wird als aktiver Bereich gesetzt.
    """
    return render_page(
        request,
        "portfolio.html",
        "Portfolioübersicht",
        "portfolio"
    )


@app.get(
    "/portfolio/dividends",
    response_class=HTMLResponse
)
def dividends_page(request: Request):
    """Stellt die Dividendenübersicht bereit.

    Test:
        - Die Dividendenübersicht ist erreichbar.
        - dividends wird als Unterbereich gesetzt.
    """
    return render_page(
        request,
        "dividends.html",
        "Dividendenübersicht",
        "portfolio",
        active_subpage="dividends"
    )


@app.get(
    "/portfolio/transactions",
    response_class=HTMLResponse
)
def transactions_page(request: Request):
    """Stellt die Transaktionshistorie bereit.

    Test:
        - Die Transaktionsseite ist erreichbar.
        - transactions wird als Unterbereich gesetzt.
    """
    return render_page(
        request,
        "transactions.html",
        "Transaktionshistorie",
        "portfolio",
        active_subpage="transactions"
    )


@app.get(
    "/portfolio/{position_id}/sell",
    response_class=HTMLResponse
)
def sell_page(
    request: Request,

    position_id: int = PathParameter(
        gt=0,
        le=2**63 - 1
    )
):
    """Stellt die Aktienverkaufsseite bereit.

    Test:
        - Eine positive Positions-ID wird übernommen.
        - Eine ungültige Positions-ID wird abgelehnt.
    """
    return render_page(
        request,
        "sell.html",
        "Aktien verkaufen",
        "portfolio",
        position_id=position_id
    )


@app.get("/settings", response_class=HTMLResponse)
def settings_page(request: Request):
    """Stellt die Einstellungen bereit.

    Test:
        - Die Einstellungen sind erreichbar.
        - settings wird als aktiver Bereich gesetzt.
    """
    return render_page(
        request,
        "settings.html",
        "Einstellungen",
        "settings"
    )


# --------------------------------------------------
# Frontend-Datenrouten
# --------------------------------------------------

@app.api_route(
    "/data/{endpoint:path}",
    methods=["GET", "POST", "PUT", "DELETE"]
)
async def forward_data(
    request: Request,
    endpoint: str
):
    """Leitet zulässige Datenanfragen weiter.

    Test:
        - GET-Anfragen werden korrekt weitergeleitet.
        - POST-Anfragen übertragen JSON-Daten.
        - PUT-Anfragen übertragen Änderungen.
        - DELETE-Anfragen liefern HTTP 204.
        - Unbekannte Endpunkte werden abgelehnt.
        - Nicht erlaubte HTTP-Methoden werden abgelehnt.
        - Backend-Fehler werden weitergegeben.
    """
    from starlette.concurrency import run_in_threadpool

    allowed_methods = get_allowed_methods(
        endpoint
    )

    if not allowed_methods:

        return create_error_response(
            404,
            "NOT_FOUND",
            "Der Endpunkt wurde nicht gefunden."
        )

    method = request.method

    if method not in allowed_methods:

        response = create_error_response(
            405,
            "METHOD_NOT_ALLOWED",
            "Die HTTP-Methode ist nicht erlaubt."
        )

        response.headers["Allow"] = ", ".join(
            sorted(allowed_methods)
        )

        return response

    token = get_bearer_token(request)

    public_endpoint = endpoint in {
        "auth/login",
        "auth/register"
    }

    if not public_endpoint and token is None:

        return create_error_response(
            401,
            "INVALID_TOKEN",
            "Eine Anmeldung ist erforderlich."
        )

    if public_endpoint:

        token = None

    backend_endpoint = f"/{endpoint}"

    try:

        if method == "GET":

            result = await run_in_threadpool(
                api_client.get,
                backend_endpoint,
                token=token,
                params=dict(request.query_params)
            )

        elif method == "POST":

            data = await read_json_body(request)

            result = await run_in_threadpool(
                api_client.post,
                backend_endpoint,
                data=data,
                token=token
            )

        elif method == "PUT":

            data = await read_json_body(request)

            result = await run_in_threadpool(
                api_client.put,
                backend_endpoint,
                data=data,
                token=token
            )

        else:

            data = await read_json_body(request)

            result = await run_in_threadpool(
                api_client.delete,
                backend_endpoint,
                token=token,
                data=data or None
            )

    except APIClientError as error:

        return create_error_response(
            status_code=error.status_code,
            error_code=error.error_code,
            message=error.message,
            field_errors=error.field_errors,
            details=error.details
        )

    if result is None:

        return Response(
            status_code=204,

            headers={
                "Cache-Control": "no-store"
            }
        )

    status_code = 200

    if (
        method == "POST"
        and endpoint in {
            "auth/register",
            "portfolio/buy",
            "portfolio/sell",
            "expenses"
        }
    ):

        status_code = 201

    return JSONResponse(
        status_code=status_code,
        content=result,

        headers={
            "Cache-Control": "no-store"
        }
    )


# End of module
