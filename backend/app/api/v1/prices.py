"""Price data router."""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional

from app.services.price_service import price_service

router = APIRouter()


@router.get("/current")
async def get_current_prices():
    """Get current prices for all 12 cryptocurrencies."""
    try:
        prices = await price_service.get_current_prices()
        return {
            "prices": prices,
            "count": len(prices),
            "updated_at": prices[list(prices.keys())[0]]["last_updated"] if prices else None,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch prices: {str(e)}")


@router.get("/{symbol}")
async def get_price(symbol: str):
    """Get current price for a specific cryptocurrency."""
    try:
        price = await price_service.get_price(symbol)
        return {"symbol": symbol.upper(), "price_usd": price}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch price: {str(e)}")


@router.get("/{symbol}/history")
async def get_price_history(
    symbol: str,
    days: int = Query(default=1, ge=1, le=365),
):
    """Get historical price data for charting."""
    try:
        history = await price_service.get_coin_history(symbol, days)
        return {
            "symbol": symbol.upper(),
            "days": days,
            **history,
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch history: {str(e)}")
