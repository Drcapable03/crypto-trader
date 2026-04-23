"""Wallet/Balance router."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.schemas.transaction import TransactionResponse, TransactionList, TransactionCreate, FundAccountRequest
from app.services.wallet_service import WalletService
from app.dependencies import get_current_user, get_current_admin

router = APIRouter()


@router.get("/balance")
async def get_balance(
    current_user: User = Depends(get_current_user),
):
    """Get all balances for the current user."""
    return {
        "USDT": current_user.usdt_balance,
        "BTC": current_user.btc_balance,
        "ETH": current_user.eth_balance,
        "SOL": current_user.sol_balance,
        "XRP": current_user.xrp_balance,
        "BNB": current_user.bnb_balance,
        "DOGE": current_user.doge_balance,
        "ADA": current_user.ada_balance,
        "AVAX": current_user.avax_balance,
        "TRX": current_user.trx_balance,
        "TON": current_user.ton_balance,
        "LINK": current_user.link_balance,
        "SHIB": current_user.shib_balance,
    }


@router.get("/transactions", response_model=TransactionList)
async def get_transactions(
    page: int = 1,
    per_page: int = 20,
    tx_type: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get transaction history."""
    result = await WalletService.get_transactions(
        db, current_user.id, page=page, per_page=per_page, tx_type=tx_type
    )
    return TransactionList(
        transactions=[TransactionResponse.model_validate(t) for t in result["transactions"]],
        total=result["total"],
        page=result["page"],
        per_page=result["per_page"],
    )


@router.post("/deposit")
async def deposit(
    data: TransactionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Deposit funds (demo - no real payment)."""
    try:
        result = await WalletService.deposit(
            db, current_user, data.amount, data.currency, data.description or "Demo deposit"
        )
        return {"message": "Deposit successful", **result}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/withdraw")
async def withdraw(
    data: TransactionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Withdraw funds."""
    try:
        result = await WalletService.withdraw(
            db, current_user, data.amount, data.currency, data.description or "Withdrawal"
        )
        return {"message": "Withdrawal successful", **result}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# Admin-only: Fund any user account
@router.post("/fund", dependencies=[Depends(get_current_admin)])
async def fund_account(
    data: FundAccountRequest,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    """Admin: Fund a user account."""
    from sqlalchemy import select
    from app.models.user import User

    result = await db.execute(select(User).where(User.id == data.user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    try:
        result = await WalletService.admin_adjust_balance(
            db, user, data.amount, data.currency, data.description, admin.id
        )
        return {"message": f"Funded {data.amount} {data.currency} to {user.email}", **result}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
