"""API v1 router aggregation."""

from fastapi import APIRouter

from app.api.v1 import auth, trading, prices, wallet, admin

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(trading.router, prefix="/trades", tags=["Trading"])
api_router.include_router(prices.router, prefix="/prices", tags=["Prices"])
api_router.include_router(wallet.router, prefix="/wallet", tags=["Wallet"])
api_router.include_router(admin.router, prefix="/admin", tags=["Admin"])
