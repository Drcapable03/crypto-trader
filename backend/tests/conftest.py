"""pytest fixtures."""

import asyncio
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import delete

from app.main import app
from app.database import get_db, Base, async_engine as _engine
from app.models.user import User
from app.models.trade import Trade
from app.models.transaction import Transaction
from app.models.audit_log import AuditLog
from app.security import get_password_hash, create_access_token


# Test database
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

test_engine = create_async_engine(TEST_DATABASE_URL, echo=False, future=True)
AsyncTestingSession = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)


async def get_test_db():
    async with AsyncTestingSession() as session:
        yield session


@pytest_asyncio.fixture(scope="session")
async def db_engine():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield test_engine
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await test_engine.dispose()


@pytest_asyncio.fixture
async def db_session(db_engine):
    async with AsyncTestingSession() as session:
        yield session
        # Cleanup after each test
        await session.execute(delete(Transaction))
        await session.execute(delete(Trade))
        await session.execute(delete(AuditLog))
        await session.execute(delete(User))
        await session.commit()


@pytest_asyncio.fixture
async def client(db_session):
    app.dependency_overrides[get_db] = lambda: db_session
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def test_user(db_session):
    user = User(
        email="test@example.com",
        hashed_password=get_password_hash("testpass123"),
        first_name="Test",
        last_name="User",
        usdt_balance=5000.0,
        role="user",
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def test_admin(db_session):
    admin = User(
        email="admin@test.com",
        hashed_password=get_password_hash("adminpass123"),
        first_name="Admin",
        last_name="User",
        usdt_balance=100000.0,
        role="admin",
        is_active=True,
    )
    db_session.add(admin)
    await db_session.commit()
    await db_session.refresh(admin)
    return admin


@pytest_asyncio.fixture
async def auth_headers(test_user):
    token = create_access_token({"sub": str(test_user.id), "email": test_user.email, "role": "user"})
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def admin_headers(test_admin):
    token = create_access_token({"sub": str(test_admin.id), "email": test_admin.email, "role": "admin"})
    return {"Authorization": f"Bearer {token}"}
