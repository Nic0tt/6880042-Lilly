
"""Modulbeschreibung

    Dieses Modul stellt die API-Endpunkte für
    Aktieninformationen und historische
    Aktienkursentwicklungen bereit.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-041.

from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    Query
)

from sqlalchemy.orm import Session

from Backend.database import get_db

from Backend.api.dependencies import get_current_user

from Backend.models.stock import Stock
from Backend.models.user import User

from Backend.services.stock_service import StockService

from Backend.schemas.stocks import (
    StockResponse,
    StockHistoryResponse
)


router = APIRouter(
    prefix="/stocks",
    tags=["Aktien"]
)


def to_utc_datetime(
    value: datetime | None
) -> datetime | None:
    """Ergänzt oder vereinheitlicht die UTC-Zeitzone.

    Args:
        value (datetime | None):
            Umzuwandelnder Zeitpunkt.

    Returns:
        datetime | None:
            Zeitpunkt mit UTC-Zeitzone oder None.

    Test:
        - None wird unverändert zurückgegeben.
        - Ein UTC-Zeitpunkt ohne Zeitzone erhält
          die UTC-Zeitzone.
        - Ein Zeitpunkt mit anderer Zeitzone
          wird nach UTC umgerechnet.
    """
    if value is None:
        return None

    if value.tzinfo is None:

        return value.replace(
            tzinfo=timezone.utc
        )

    return value.astimezone(
        timezone.utc
    )


def build_stock_response(
    stock: Stock,
    service: StockService
) -> StockResponse:
    """Erstellt die vollständige Aktienantwort.

    Args:
        stock (Stock): Aktienobjekt.
        service (StockService): Aktienservice.

    Returns:
        StockResponse: Vollständige Aktieninformationen.

    Test:
        - Gespeicherte Aktienattribute werden übernommen.
        - Kursveränderungen werden berechnet.
        - Fehlende Dividenden bleiben None.
        - Veraltete Kursdaten werden gekennzeichnet.
    """
    return StockResponse(
        stock_id=stock.stock_id,
        company_name=stock.company_name,
        ticker=stock.ticker,
        current_price=stock.current_price,
        previous_close=stock.previous_close,

        price_change=service.calculate_price_change(
            stock.stock_id
        ),

        price_change_percentage=(
            service.calculate_price_change_percentage(
                stock.stock_id
            )
        ),

        annual_dividend=stock.annual_dividend,

        dividend_yield=service.calculate_dividend_yield(
            stock.stock_id
        ),

        dividend_frequency=stock.dividend_frequency,

        last_updated=to_utc_datetime(
            stock.last_updated
        ),

        dividend_updated=to_utc_datetime(
            stock.dividend_updated
        ),

        price_update_successful=(
            stock.price_update_successful
        ),

        stock_data_current=service.is_stock_data_current(
            stock.stock_id
        )
    )


@router.get(
    "",
    response_model=list[StockResponse]
)
def get_stocks(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> list[StockResponse]:
    """Liefert alle verfügbaren Aktien.

    Test:
        - Alle vorhandenen Aktien werden zurückgegeben.
        - Eine leere Datenbank liefert eine leere Liste.
        - Eine Anfrage ohne Anmeldung führt
          zu HTTP 401.
        - Veraltete Aktienkurse bleiben sichtbar.
    """
    service = StockService(db)

    stocks = service.get_all_stocks()

    return [
        build_stock_response(
            stock,
            service
        )
        for stock in stocks
    ]


@router.get(
    "/{stock_id}",
    response_model=StockResponse
)
def get_stock(
    stock_id: int = Path(
        gt=0,
        le=2**63 - 1
    ),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> StockResponse:
    """Liefert die Informationen einer einzelnen Aktie.

    Test:
        - Eine vorhandene Aktie führt zu HTTP 200.
        - Eine unbekannte Aktie führt zu HTTP 404.
        - Eine negative Aktien-ID führt zu HTTP 422.
        - Eine Anfrage ohne Anmeldung führt
          zu HTTP 401.
    """
    service = StockService(db)

    try:

        stock = service.get_stock(
            stock_id
        )

    except LookupError:

        raise HTTPException(
            status_code=404,
            detail="Die Aktie wurde nicht gefunden."
        ) from None

    return build_stock_response(
        stock,
        service
    )


@router.get(
    "/{stock_id}/history",
    response_model=list[StockHistoryResponse]
)
def get_stock_history(
    stock_id: int = Path(
        gt=0,
        le=2**63 - 1
    ),
    start_date: datetime = Query(...),
    end_date: datetime = Query(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> list[StockHistoryResponse]:
    """Liefert historische Kurse eines Zeitraums.

    Test:
        - Historische Kurse werden chronologisch
          zurückgegeben.
        - Die Entwicklung beginnt bei null Prozent.
        - Ein Zeitraum ohne Kurse liefert eine
          leere Liste.
        - Ein umgekehrter Zeitraum führt zu HTTP 400.
        - Eine unbekannte Aktie führt zu HTTP 404.
    """
    service = StockService(db)

    try:

        service.get_stock(
            stock_id
        )

        start_date = to_utc_datetime(
            start_date
        )

        end_date = to_utc_datetime(
            end_date
        )

        if start_date > end_date:

            raise ValueError(
                "Der Beginn muss vor dem Ende liegen."
            )

        history = service.get_stock_price_history(
            stock_id,
            start_date,
            end_date
        )

        performance = (
            service.calculate_historical_performance(
                stock_id,
                start_date,
                end_date
            )
        )

        return [
            StockHistoryResponse(
                recorded_at=to_utc_datetime(
                    entry.recorded_at
                ),
                price=entry.price,
                performance_percentage=percentage
            )
            for entry, (_, percentage)
            in zip(
                history,
                performance,
                strict=True
            )
        ]

    except LookupError:

        raise HTTPException(
            status_code=404,
            detail="Die Aktie wurde nicht gefunden."
        ) from None

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from None


# End of module
