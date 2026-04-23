"""Trading endpoint tests."""

import pytest
from decimal import Decimal
from unittest.mock import patch, AsyncMock


@pytest.mark.asyncio
class TestTrading:

    async def test_get_trading_config(self, client, auth_headers):
        """Test getting trading configuration."""
        response = await client.get("/api/v1/trades/config", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "cryptocurrencies" in data
        assert "timeframes" in data
        assert len(data["cryptocurrencies"]) == 12
        assert len(data["timeframes"]) == 4
        assert data["min_stake"] == 1.0

    async def test_get_trade_history(self, client, auth_headers, test_user, db_session):
        """Test getting trade history."""
        from app.models.trade import Trade
        from decimal import Decimal
        from datetime import datetime, timezone, timedelta

        trade = Trade(
            user_id=test_user.id,
            crypto_symbol="BTC",
            direction="UP",
            stake=Decimal("100"),
            timeframe_seconds=60,
            payout_rate=Decimal("1.78"),
            entry_price=Decimal("50000"),
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=5),
            status="pending",
        )
        db_session.add(trade)
        await db_session.commit()

        response = await client.get("/api/v1/trades/history", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
        assert len(data["trades"]) >= 1

    async def test_place_trade_insufficient_balance(self, client, auth_headers, test_user):
        """Test placing trade with insufficient balance."""
        with patch("app.services.price_service.price_service.get_price", new_callable=AsyncMock) as mock_price:
            mock_price.return_value = 50000.0

            response = await client.post("/api/v1/trades/place",
                headers=auth_headers,
                json={
                    "crypto_symbol": "BTC",
                    "direction": "UP",
                    "stake": 999999,
                    "timeframe_seconds": 60,
                }
            )
            assert response.status_code == 400
            assert "Insufficient" in response.json()["detail"]

    async def test_place_trade_invalid_crypto(self, client, auth_headers):
        """Test placing trade with invalid crypto."""
        response = await client.post("/api/v1/trades/place",
            headers=auth_headers,
            json={
                "crypto_symbol": "INVALID",
                "direction": "UP",
                "stake": 100,
                "timeframe_seconds": 60,
            }
        )
        assert response.status_code == 422

    async def test_place_trade_invalid_timeframe(self, client, auth_headers):
        """Test placing trade with invalid timeframe."""
        response = await client.post("/api/v1/trades/place",
            headers=auth_headers,
            json={
                "crypto_symbol": "BTC",
                "direction": "UP",
                "stake": 100,
                "timeframe_seconds": 123,
            }
        )
        assert response.status_code == 422
