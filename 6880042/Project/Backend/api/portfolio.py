
"""Modulbeschreibung

    Dieses Modul stellt die API-Endpunkte für
    die Portfolioübersicht, Kaufpositionen,
    Transaktionshistorie sowie Kauf- und
    Verkaufsinformationen bereit.

    author: Lilly Dürr
    date: 2026-11-15
    version: 1.0.0
    licence: All rights reserved
"""

# KI-Unterstützung Siehe KI-Log: KI-043.

from decimal import Decimal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path
)

from fastapi.responses import JSONResponse

from sqlalchemy.orm import Session

from Backend.config import CONFIG

from Backend.database import get_db

from Backend.api.dependencies import get_current_user

from Backend.api.stocks import (
    build_stock_response,
    to_utc_datetime
)

from Backend.models.user import User
from Backend.models.portfolio_position import PortfolioPosition
from Backend.models.transaction import Transaction

from Backend.services.portfolio_service import PortfolioService

from Backend.schemas.errors import (
    ErrorResponse,
    PriceChangedDetails
)

from Backend.schemas.portfolio import (
    BuyStockRequest,
    SellStockRequest,
    PortfolioPositionResponse,
    PortfolioStockResponse,
    PortfolioResponse,
    BuyStockInfoResponse,
    SellStockInfoResponse,
    TransactionResponse
)


router = APIRouter(
    prefix="/portfolio",
    tags=["Portfolio"]
)


def build_position_response(
    position: PortfolioPosition,
    service: PortfolioService
) -> PortfolioPositionResponse:
    """Erstellt die Antwort einer einzelnen Kaufposition.

    Test:
        - Ursprüngliche und verbleibende Kosten
          werden korrekt dargestellt.
        - Gewinne und Verluste werden berechnet.
        - Fehlende aktuelle Kurse führen zu None.
        - Eine vollständig verkaufte Position
          besitzt keine verbleibenden Kosten.
    """
    original_cost = (
        position.original_quantity
        * position.purchase_price
    )

    remaining_cost = service._calculate_position_cost(
        position
    )

    current_value = service._calculate_position_value(
        position
    )

    profit_loss = None
    profit_loss_percentage = None

    if current_value is not None:

        profit_loss = (
            current_value - remaining_cost
        )

        if remaining_cost > 0:

            profit_loss_percentage = (
                profit_loss / remaining_cost * 100
            )

        else:

            profit_loss_percentage = Decimal("0.00")

    return PortfolioPositionResponse(
        position_id=position.position_id,

        purchase_date=to_utc_datetime(
            position.purchase_date
        ),

        original_quantity=position.original_quantity,

        remaining_quantity=position.remaining_quantity,

        purchase_price=position.purchase_price,

        original_cost=original_cost,

        remaining_cost=remaining_cost,

        current_value=current_value,

        unrealized_profit_loss=profit_loss,

        unrealized_profit_loss_percentage=(
            profit_loss_percentage
        )
    )


def build_transaction_response(
    transaction: Transaction,
    user_id: int,
    service: PortfolioService
) -> TransactionResponse:
    """Erstellt die Antwort einer Transaktion.

    Test:
        - Unternehmensinformationen werden ergänzt.
        - Kauftransaktionen enthalten keinen
          realisierten Gewinn.
        - Verkaufstransaktionen enthalten den
          realisierten Gewinn oder Verlust.
        - Fremde Kaufpositionen werden abgelehnt.
    """
    position = service.get_position(
        user_id,
        transaction.position_id
    )

    stock = service.stock_service.get_stock(
        position.stock_id
    )

    profit_loss = None
    profit_loss_percentage = None

    if transaction.transaction_type == "SELL":

        profit_loss = service.calculate_realized_profit_loss(
            user_id,
            transaction.transaction_id
        )

        profit_loss_percentage = (
            service.calculate_realized_profit_loss_percentage(
                user_id,
                transaction.transaction_id
            )
        )

    return TransactionResponse(
        transaction_id=transaction.transaction_id,

        position_id=transaction.position_id,

        company_name=stock.company_name,

        ticker=stock.ticker,

        transaction_type=transaction.transaction_type,

        transaction_date=to_utc_datetime(
            transaction.transaction_date
        ),

        quantity=transaction.quantity,

        transaction_price=transaction.transaction_price,

        total_amount=transaction.total_amount,

        realized_profit_loss=profit_loss,

        realized_profit_loss_percentage=(
            profit_loss_percentage
        )
    )


@router.get(
    "",
    response_model=PortfolioResponse
)
def get_portfolio(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> PortfolioResponse:
    """Liefert die vollständige Portfolioübersicht.

    Test:
        - Ein leeres Portfolio besitzt den Wert null.
        - Mehrere Kaufpositionen derselben Aktie
          werden zusammengefasst.
        - Fremde Aktienbestände werden nicht angezeigt.
        - Fehlende aktuelle Kurse werden berücksichtigt.
    """
    service = PortfolioService(db)

    overview = service.get_portfolio_overview(
        user.user_id
    )

    stocks = []

    for group in overview:

        stock = service.stock_service.get_stock(
            group["stock_id"]
        )

        positions = []

        for position_data in group["positions"]:

            position = service.get_position(
                user.user_id,
                position_data["position_id"]
            )

            positions.append(
                build_position_response(
                    position,
                    service
                )
            )

        stocks.append(
            PortfolioStockResponse(
                stock=build_stock_response(
                    stock,
                    service.stock_service
                ),

                total_quantity=group["quantity"],

                remaining_cost=group["total_cost"],

                current_value=group["current_value"],

                unrealized_profit_loss=group["profit_loss"],

                unrealized_profit_loss_percentage=(
                    group["profit_loss_percentage"]
                ),

                positions=positions
            )
        )

    return PortfolioResponse(
        portfolio_value=service.calculate_portfolio_value(
            user.user_id
        ),

        unrealized_profit_loss=(
            service.calculate_unrealized_profit_loss(
                user.user_id
            )
        ),

        unrealized_profit_loss_percentage=(
            service.calculate_unrealized_profit_loss_percentage(
                user.user_id
            )
        ),

        stocks=stocks
    )


@router.get(
    "/positions",
    response_model=list[PortfolioPositionResponse]
)
def get_positions(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> list[PortfolioPositionResponse]:
    """Liefert alle aktiven Kaufpositionen.

    Test:
        - Aktive Kaufpositionen werden zurückgegeben.
        - Vollständig verkaufte Positionen werden
          nicht zurückgegeben.
        - Fremde Positionen werden nicht angezeigt.
    """
    service = PortfolioService(db)

    positions = service.get_portfolio_positions(
        user.user_id
    )

    return [
        build_position_response(
            position,
            service
        )
        for position in positions
    ]


@router.get(
    "/transactions",
    response_model=list[TransactionResponse]
)
def get_transactions(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> list[TransactionResponse]:
    """Liefert die vollständige Transaktionshistorie.

    Test:
        - Kauf- und Verkaufstransaktionen werden
          zurückgegeben.
        - Ein Benutzer ohne Transaktionen erhält
          eine leere Liste.
        - Fremde Transaktionen werden nicht angezeigt.
        - Neuere Transaktionen erscheinen zuerst.
    """
    service = PortfolioService(db)

    transactions = service.get_transaction_history(
        user.user_id
    )

    return [
        build_transaction_response(
            transaction,
            user.user_id,
            service
        )
        for transaction in transactions
    ]


@router.get(
    "/buy/{stock_id}",
    response_model=BuyStockInfoResponse
)
def get_buy_info(
    stock_id: int = Path(
        gt=0,
        le=2**63 - 1
    ),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> BuyStockInfoResponse:
    """Liefert Informationen vor einem Aktienkauf.

    Test:
        - Aktieninformationen und Guthaben werden
          zurückgegeben.
        - Die maximal kaufbare Anzahl wird berechnet.
        - Eine unbekannte Aktie führt zu HTTP 404.
        - Bei veralteten Kursen beträgt die maximal
          kaufbare Anzahl null.
    """
    service = PortfolioService(db)

    try:

        stock = service.stock_service.get_stock(
            stock_id
        )

        return BuyStockInfoResponse(
            stock=build_stock_response(
                stock,
                service.stock_service
            ),

            cash_balance=service.bank_service.get_balance(
                user.user_id
            ),

            max_buyable_quantity=(
                service.get_max_buyable_quantity(
                    user.user_id,
                    stock_id
                )
            )
        )

    except LookupError:

        raise HTTPException(
            status_code=404,
            detail="Die Aktie wurde nicht gefunden."
        ) from None


@router.get(
    "/sell/{position_id}",
    response_model=SellStockInfoResponse
)
def get_sell_info(
    position_id: int = Path(
        gt=0,
        le=2**63 - 1
    ),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> SellStockInfoResponse:
    """Liefert Informationen vor einem Aktienverkauf.

    Test:
        - Eine eigene Kaufposition wird zurückgegeben.
        - Die verbleibende Aktienanzahl entspricht
          der maximal verkaufbaren Anzahl.
        - Eine fremde Kaufposition führt zu HTTP 404.
        - Eine unbekannte Position führt zu HTTP 404.
    """
    service = PortfolioService(db)

    try:

        position = service.get_position(
            user.user_id,
            position_id
        )

        stock = service.stock_service.get_stock(
            position.stock_id
        )

        return SellStockInfoResponse(
            stock=build_stock_response(
                stock,
                service.stock_service
            ),

            position=build_position_response(
                position,
                service
            ),

            max_sellable_quantity=(
                service.get_max_sellable_quantity(
                    user.user_id,
                    position_id
                )
            )
        )

    except LookupError:

        raise HTTPException(
            status_code=404,
            detail="Die Kaufposition wurde nicht gefunden."
        ) from None


# --------------------------------------------------
# Aktienkauf und Aktienverkauf
# --------------------------------------------------


def build_error_response(
    status_code: int,
    error_code: str,
    message: str,
    details: PriceChangedDetails | None = None
) -> JSONResponse:
    """Erstellt eine strukturierte Fehlerantwort.

    Test:
        - Der angegebene HTTP-Statuscode wird verwendet.
        - Fehlercode und Fehlermeldung werden übertragen.
        - Optionale Kursdetails werden serialisiert.
    """
    error = ErrorResponse(
        error_code=error_code,
        message=message,
        details=details
    )

    return JSONResponse(
        status_code=status_code,
        content=error.model_dump(
            mode="json"
        )
    )


def refresh_trade_price(
    service: PortfolioService,
    stock_id: int
) -> Decimal | None:
    """Aktualisiert den Kurs vor einer Transaktion.

    Die Kursaktualisierung wird unabhängig von der
    anschließenden Handelstransaktion gespeichert.

    Test:
        - Bei deaktivierter externer Aktualisierung
          wird kein externer Abruf durchgeführt.
        - Ein erfolgreich aktualisierter Kurs
          wird gespeichert und zurückgegeben.
        - Ein fehlgeschlagener Kursabruf liefert None.
        - Ein ungültiger Kurs wird nicht verwendet.
    """
    if not CONFIG["external_data_updates_enabled"]:

        return None

    try:

        service.stock_service.refresh_stock_price(
            stock_id
        )

    except ValueError:

        # Auch ein fehlgeschlagener Aktualisierungs-
        # versuch muss gespeichert werden.

        service.db.commit()

        return None

    service.db.commit()

    service.db.expire_all()

    stock = service.stock_service.get_stock(
        stock_id
    )

    if not service.stock_service.is_stock_data_current(
        stock_id
    ):

        return None

    return stock.current_price


def build_price_changed_response(
    confirmed_price: Decimal,
    current_price: Decimal,
    quantity: int,
    max_quantity: int
) -> JSONResponse:
    """Erstellt die Fehlerantwort bei Kursänderungen.

    Test:
        - Ein gestiegener Kurs führt zu HTTP 409.
        - Ein gesunkener Kurs führt zu HTTP 409.
        - Der neue Gesamtbetrag wird berechnet.
        - Die aktualisierte maximale Anzahl
          wird übertragen.
    """
    details = PriceChangedDetails(
        confirmed_price=confirmed_price,

        current_price=current_price,

        new_total_amount=(
            current_price * quantity
        ),

        max_quantity=max_quantity
    )

    return build_error_response(
        status_code=409,
        error_code="PRICE_CHANGED",
        message=(
            "Der Aktienkurs hat sich verändert. "
            "Bitte bestätige den neuen Kurs."
        ),
        details=details
    )


@router.post(
    "/buy",
    response_model=TransactionResponse,
    status_code=201,
    responses={
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
        503: {"model": ErrorResponse}
    }
)
def buy_stock(
    request: BuyStockRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Führt einen Aktienkauf durch.

    Test:
        - Ein gültiger Kauf führt zu HTTP 201.
        - Eine Kursänderung führt zu HTTP 409.
        - Unzureichendes Guthaben führt zu HTTP 409.
        - Ein fehlender aktueller Kurs führt
          zu HTTP 503.
        - Eine unbekannte Aktie führt zu HTTP 404.
        - Bei Fehlern wird die Handelstransaktion
          zurückgesetzt.
    """
    service = PortfolioService(db)

    user_id = user.user_id

    try:

        service.stock_service.get_stock(
            request.stock_id
        )

        current_price = refresh_trade_price(
            service,
            request.stock_id
        )

        if current_price is None:

            return build_error_response(
                status_code=503,
                error_code="STOCK_DATA_UNAVAILABLE",
                message=(
                    "Ein aktueller Aktienkurs "
                    "ist nicht verfügbar."
                )
            )

        max_quantity = (
            service.get_max_buyable_quantity(
                user_id,
                request.stock_id
            )
        )

        if current_price != request.confirmed_price:

            return build_price_changed_response(
                request.confirmed_price,
                current_price,
                request.quantity,
                max_quantity
            )

        if request.quantity > max_quantity:

            return build_error_response(
                status_code=409,
                error_code="INSUFFICIENT_BALANCE",
                message=(
                    "Das verfügbare Guthaben "
                    "reicht für den Kauf nicht aus."
                )
            )

        transaction = service.buy_stock(
            user_id,
            request.stock_id,
            request.quantity,
            request.confirmed_price
        )

        response = build_transaction_response(
            transaction,
            user_id,
            service
        )

        db.commit()

        return response

    except LookupError:

        db.rollback()

        return build_error_response(
            status_code=404,
            error_code="STOCK_NOT_FOUND",
            message="Die Aktie wurde nicht gefunden."
        )

    except ValueError:

        db.rollback()

        return build_error_response(
            status_code=409,
            error_code="TRADE_CONFLICT",
            message=(
                "Der Kauf konnte aufgrund geänderter "
                "Handelsbedingungen nicht durchgeführt "
                "werden. Bitte überprüfe deine Angaben."
            )
        )

    except Exception:

        db.rollback()

        raise


@router.post(
    "/sell",
    response_model=TransactionResponse,
    status_code=201,
    responses={
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
        503: {"model": ErrorResponse}
    }
)
def sell_stock(
    request: SellStockRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Führt einen Aktienverkauf durch.

    Test:
        - Ein gültiger Verkauf führt zu HTTP 201.
        - Der Verkaufserlös wird gutgeschrieben.
        - Eine Kursänderung führt zu HTTP 409.
        - Ein unzureichender Aktienbestand führt
          zu HTTP 409.
        - Eine fremde Position führt zu HTTP 404.
        - Bei Fehlern wird die Handelstransaktion
          zurückgesetzt.
    """
    service = PortfolioService(db)

    user_id = user.user_id

    try:

        position = service.get_position(
            user_id,
            request.position_id
        )

        stock_id = position.stock_id

        current_price = refresh_trade_price(
            service,
            stock_id
        )

        if current_price is None:

            return build_error_response(
                status_code=503,
                error_code="STOCK_DATA_UNAVAILABLE",
                message=(
                    "Ein aktueller Aktienkurs "
                    "ist nicht verfügbar."
                )
            )

        max_quantity = (
            service.get_max_sellable_quantity(
                user_id,
                request.position_id
            )
        )

        if current_price != request.confirmed_price:

            return build_price_changed_response(
                request.confirmed_price,
                current_price,
                request.quantity,
                max_quantity
            )

        if request.quantity > max_quantity:

            return build_error_response(
                status_code=409,
                error_code="INSUFFICIENT_QUANTITY",
                message=(
                    "Die gewünschte Aktienanzahl "
                    "überschreitet den verfügbaren Bestand."
                )
            )

        transaction = service.sell_stock(
            user_id,
            request.position_id,
            request.quantity,
            request.confirmed_price
        )

        response = build_transaction_response(
            transaction,
            user_id,
            service
        )

        db.commit()

        return response

    except LookupError:

        db.rollback()

        return build_error_response(
            status_code=404,
            error_code="POSITION_NOT_FOUND",
            message="Die Kaufposition wurde nicht gefunden."
        )

    except ValueError:

        db.rollback()

        return build_error_response(
            status_code=409,
            error_code="TRADE_CONFLICT",
            message=(
                "Der Verkauf konnte aufgrund geänderter "
                "Handelsbedingungen nicht durchgeführt "
                "werden. Bitte überprüfe deine Angaben."
            )
        )

    except Exception:

        db.rollback()

        raise

# End of module
