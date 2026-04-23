"""Trading router."""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.schemas.trade import TradeCreate, TradeResponse, TradeList, TradeFilter
from app.services.trade_service import TradeService
from app.dependencies import get_current_user
from app.celery_tasks.tasks import schedule_trade_resolution

router = APIRouter()


@router.post("/place", response_model=TradeResponse)
async def place_trade(
    trade_data: TradeCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Place a new binary option trade."""
    try:
        trade = await TradeService.create_trade(
            db=db,
            user=current_user,
            trade_data=trade_data,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )

        # Schedule resolution via Celery
        from datetime import datetime, timezone
        delay_seconds = max(0, int((trade.expires_at - datetime.now(timezone.utc)).total_seconds()))
        schedule_trade_resolution.delay(str(trade.id), delay_seconds)

        return TradeResponse.model_validate(trade)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/history", response_model=TradeList)
async def get_trade_history(
    status: str = None,
    crypto_symbol: str = None,
    direction: str = None,
    page: int = 1,
    per_page: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get user trade history with optional filters."""
    filters = TradeFilter(
        status=status,
        crypto_symbol=crypto_symbol,
        direction=direction,
        page=page,
        per_page=per_page,
    )

    result = await TradeService.get_user_trades(db, current_user.id, filters)

    return TradeList(
        trades=[TradeResponse.model_validate(t) for t in result["trades"]],
        total=result["total"],
        page=result["page"],
        per_page=result["per_page"],
    )


@router.get("/active")
async def get_active_trades(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get currently active (pending) trades for the user."""
    filters = TradeFilter(status="pending", page=1, per_page=100)
    result = await TradeService.get_user_trades(db, current_user.id, filters)

    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)

    trades_data = []
    for t in result["trades"]:
        td = TradeResponse.model_validate(t)
        remaining = max(0, int((t.expires_at - now).total_seconds()))
        d = td.model_dump()
        d["seconds_remaining"] = remaining
        trades_data.append(d)

    return {"trades": trades_data, "total": result["total"]}


@router.get("/config")
async def get_trading_config():
    """Get trading configuration (timeframes, payout rates)."""
    from app.core.constants import TRADING_TIMEFRAMES, CRYPTO_MAP, MIN_STAKE, MAX_STAKE

    timeframes = []
    for seconds, info in TRADING_TIMEFRAMES.items():
        from app.core.constants import DEFAULT_PAYOUT_RATES
        timeframes.append({
            "seconds": seconds,
            **info,
            "payout_rate": DEFAULT_PAYOUT_RATES.get(seconds, 1.78),
        })

    cryptos = [
        {"symbol": k, **v}
        for k, v in CRYPTO_MAP.items()
    ]

    return {
        "cryptocurrencies": cryptos,
        "timeframes": timeframes,
        "min_stake": MIN_STAKE,
        "max_stake": MAX_STAKE,
    }
