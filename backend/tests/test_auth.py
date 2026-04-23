"""Authentication endpoint tests."""

import pytest


@pytest.mark.asyncio
class TestAuth:

    async def test_register_success(self, client):
        """Test successful user registration."""
        response = await client.post("/api/v1/auth/register", json={
            "email": "newuser@test.com",
            "password": "password123",
            "first_name": "New",
            "last_name": "User",
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    async def test_register_duplicate_email(self, client, test_user):
        """Test registration with existing email."""
        response = await client.post("/api/v1/auth/register", json={
            "email": "test@example.com",
            "password": "password123",
        })
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"]

    async def test_login_success(self, client, test_user):
        """Test successful login."""
        response = await client.post("/api/v1/auth/login", json={
            "email": "test@example.com",
            "password": "testpass123",
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    async def test_login_invalid_credentials(self, client):
        """Test login with wrong password."""
        response = await client.post("/api/v1/auth/login", json={
            "email": "test@example.com",
            "password": "wrongpassword",
        })
        assert response.status_code == 401
        assert "Invalid" in response.json()["detail"]

    async def test_get_me_authenticated(self, client, auth_headers, test_user):
        """Test getting profile with valid token."""
        response = await client.get("/api/v1/auth/me", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["full_name"] == "Test User"
        assert data["usdt_balance"] == 5000.0

    async def test_get_me_unauthenticated(self, client):
        """Test getting profile without token."""
        response = await client.get("/api/v1/auth/me")
        assert response.status_code == 401

    async def test_change_password(self, client, auth_headers, test_user, db_session):
        """Test password change."""
        response = await client.post("/api/v1/auth/change-password", 
            headers=auth_headers,
            json={
                "current_password": "testpass123",
                "new_password": "newpassword456",
            }
        )
        assert response.status_code == 200
        assert "successfully" in response.json()["message"]

    async def test_update_profile(self, client, auth_headers, test_user):
        """Test profile update."""
        response = await client.patch("/api/v1/auth/me",
            headers=auth_headers,
            json={
                "first_name": "Updated",
                "last_name": "Name",
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["first_name"] == "Updated"
        assert data["last_name"] == "Name"
        assert data["full_name"] == "Updated Name"
