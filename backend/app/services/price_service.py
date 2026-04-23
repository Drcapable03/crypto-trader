"""CoinGecko price service."""

import asyncio
from datetime import datetime, timezone
from typing import Optional

import httpx

from app.core.constants import (
    CRYPTO_MAP, COINGECKO_API_BASE, PRICE_CACHE_TTL, CG_ID_TO_SYMBOL
)

# Simple in-memory cache
_price_cache: dict = {}
_cache_timestamp: Optional[datetime] = None


class PriceService:
    """Service for fetching cryptocurrency prices from CoinGecko."""

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=10.0, base_url=COINGECKO_API_BASE)

    async def get_current_prices(self) -> dict:
        """Fetch current prices for all 12 cryptos."""
        global _price_cache, _cache_timestamp

        now = datetime.now(timezone.utc)
        if _cache_timestamp and (now - _cache_timestamp).seconds < PRICE_CACHE_TTL:
            if _price_cache:
                return _price_cache

        ids = ",".join(c["id"] for c in CRYPTO_MAP.values())

        try:
            response = await self.client.get(
                "/simple/price",
                params={
                    "ids": ids,
                    "vs_currencies": "usd",
                    "include_24hr_change": "true",
                    "include_24hr_vol": "true",
                    "include_market_cap": "true",
                },
            )
            response.raise_for_status()
            data = response.json()

            result = {}
            for cg_id, info in data.items():
                symbol = CG_ID_TO_SYMBOL.get(cg_id, cg_id)
                result[symbol] = {
                    "coingecko_id": cg_id,
                    "name": CRYPTO_MAP.get(symbol, {}).get("name", symbol),
                    "symbol": symbol,
                    "price_usd": info.get("usd", 0),
                    "change_24h": info.get("usd_24h_change", 0),
                    "volume_24h": info.get("usd_24h_vol", 0),
                    "market_cap": info.get("usd_market_cap", 0),
                    "last_updated": now,
                }

            _price_cache = result
            _cache_timestamp = now
            return result

        except httpx.HTTPError as e:
            # Return cached data if available, otherwise raise
            if _price_cache:
                return _price_cache
            raise Exception(f"Failed to fetch prices: {str(e)}")

    async def get_price(self, symbol: str) -> float:
        """Get current price for a single crypto."""
        prices = await self.get_current_prices()
        symbol = symbol.upper()
        if symbol not in prices:
            raise ValueError(f"Price not found for {symbol}")
        return prices[symbol]["price_usd"]

    async def get_coin_history(self, symbol: str, days: int = 1) -> dict:
        """Get historical price data for charting."""
        symbol = symbol.upper()
        if symbol not in CRYPTO_MAP:
            raise ValueError(f"Unsupported cryptocurrency: {symbol}")

        cg_id = CRYPTO_MAP[symbol]["id"]

        try:
            response = await self.client.get(
                f"/coins/{cg_id}/market_chart",
                params={"vs_currency": "usd", "days": days},
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            raise Exception(f"Failed to fetch history: {str(e)}")

    async def close(self):
        await self.client.aclose()


# Global instance
price_service = PriceService()
