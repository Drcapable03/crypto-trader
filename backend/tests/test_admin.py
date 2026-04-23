"""Admin endpoint tests."""

import pytest


@pytest.mark.asyncio
class TestAdmin:

    async def test_admin_dashboard(self, client, admin_headers):
        """Test admin dashboard stats."""
        response = await client.get("/api/v1/admin/dashboard", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert "total_users" in data
        assert "pending_trades" in data

    async def test_admin_list_users(self, client, admin_headers, test_user):
        """Test listing users as admin."""
        response = await client.get("/api/v1/admin/users", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert "users" in data
        assert "total" in data
        assert data["total"] >= 1

    async def test_admin_list_users_forbidden(self, client, auth_headers):
        """Test that non-admin cannot list users."""
        response = await client.get("/api/v1/admin/users", headers=auth_headers)
        assert response.status_code == 403
        assert "Admin access required" in response.json()["detail"]

    async def test_admin_fund_account(self, client, admin_headers, test_user):
        """Test admin funding a user account."""
        response = await client.post("/api/v1/wallet/fund",
            headers=admin_headers,
            json={
                "user_id": str(test_user.id),
                "amount": 5000,
                "currency": "USDT",
                "description": "Test funding",
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "Funded" in data["message"]
        assert data["amount"] == 5000

    async def test_admin_get_settings(self, client, admin_headers):
        """Test getting system settings."""
        response = await client.get("/api/v1/admin/settings", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert "payout_60" in data
        assert "trading_enabled" in data

    async def test_admin_update_settings(self, client, admin_headers):
        """Test updating system settings."""
        response = await client.patch("/api/v1/admin/settings",
            headers=admin_headers,
            json={
                "payout_1m": 1.80,
                "payout_5m": 1.88,
                "payout_15m": 1.93,
                "payout_30m": 1.95,
                "trading_enabled": True,
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["payout_60"] == 1.80
