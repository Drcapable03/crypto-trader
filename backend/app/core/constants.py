"""Application constants."""

# 12 Supported Cryptocurrencies → CoinGecko IDs
CRYPTO_MAP = {
    "BTC": {"id": "bitcoin", "name": "Bitcoin", "symbol": "BTC"},
    "ETH": {"id": "ethereum", "name": "Ethereum", "symbol": "ETH"},
    "SOL": {"id": "solana", "name": "Solana", "symbol": "SOL"},
    "XRP": {"id": "ripple", "name": "XRP", "symbol": "XRP"},
    "BNB": {"id": "binancecoin", "name": "BNB", "symbol": "BNB"},
    "DOGE": {"id": "dogecoin", "name": "Dogecoin", "symbol": "DOGE"},
    "ADA": {"id": "cardano", "name": "Cardano", "symbol": "ADA"},
    "AVAX": {"id": "avalanche-2", "name": "Avalanche", "symbol": "AVAX"},
    "TRX": {"id": "tron", "name": "TRON", "symbol": "TRX"},
    "TON": {"id": "the-open-network", "name": "Toncoin", "symbol": "TON"},
    "LINK": {"id": "chainlink", "name": "Chainlink", "symbol": "LINK"},
    "SHIB": {"id": "shiba-inu", "name": "Shiba Inu", "symbol": "SHIB"},
}

CG_ID_TO_SYMBOL = {v["id"]: k for k, v in CRYPTO_MAP.items()}

# Trading timeframes
TRADING_TIMEFRAMES = {
    60: {"label": "1M", "name": "1 minute", "seconds": 60},
    300: {"label": "5M", "name": "5 minutes", "seconds": 300},
    900: {"label": "15M", "name": "15 minutes", "seconds": 900},
    1800: {"label": "30M", "name": "30 minutes", "seconds": 1800},
}

DEFAULT_PAYOUT_RATES = {
    60: 1.78,
    300: 1.85,
    900: 1.90,
    1800: 1.92,
}

MIN_STAKE = 1.0
MAX_STAKE = 10000.0
DEFAULT_BALANCE = 1000.0

class TradeStatus:
    PENDING = "pending"
    WON = "won"
    LOST = "lost"
    CANCELLED = "cancelled"

class TransactionType:
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRADE_WIN = "trade_win"
    TRADE_LOSS = "trade_loss"
    TRADE_STAKE = "trade_stake"
    ADMIN_ADJUSTMENT = "admin_adjustment"

class UserRole:
    USER = "user"
    ADMIN = "admin"

COINGECKO_API_BASE = "https://api.coingecko.com/api/v3"
PRICE_CACHE_TTL = 5
