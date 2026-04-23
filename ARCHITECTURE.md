
===============================================================================
               CRYPTEX - SIMULATED CRYPTO BINARY-OPTIONS TRADING PLATFORM
                            Complete Project Architecture
===============================================================================

PROJECT ROOT: crypto-trader/
│
├── docker-compose.yml          # Multi-container orchestration (web, db, redis, celery, nginx)
├── .env.example                # All environment variables template
├── README.md                   # Full setup and run instructions
│
├── nginx/
│   └── nginx.conf              # Reverse proxy config (web → FastAPI, frontend → Next.js)
│
├── backend/                    # FastAPI + SQLAlchemy 2.0 Backend
│   ├── Dockerfile              # Python 3.12 backend container
│   ├── requirements.txt        # All Python dependencies
│   ├── alembic.ini             # Alembic migration config
│   ├── pytest.ini              # pytest configuration
│   ├── seed.py                 # Initial data seed (admin, demo users, sample trades)
│   │
│   ├── alembic/
│   │   ├── env.py              # Alembic environment (DB connection)
│   │   └── versions/           # Auto-generated migration files
│   │
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py             # FastAPI app entry point, CORS, middleware
│   │   ├── config.py           # Settings from environment variables
│   │   ├── database.py         # SQLAlchemy engine, session, Base
│   │   ├── dependencies.py     # Auth deps (get_current_user, admin_required)
│   │   ├── security.py         # JWT, bcrypt hashing, TOTP
│   │   │
│   │   ├── core/
│   │   │   └── constants.py    # 12 crypto mappings, payout rates, defaults
│   │   │
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── user.py         # User model (auth, balances, role, 2FA)
│   │   │   ├── trade.py        # Trade/BinaryOption model (entry, exit, outcome)
│   │   │   ├── transaction.py  # Balance ledger (deposit, withdrawal, trade P&L)
│   │   │   ├── audit_log.py    # Admin action audit trail
│   │   │   └── system_setting.py # Configurable payout rates, global pause
│   │   │
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── user.py         # UserCreate, UserUpdate, UserResponse, UserLogin
│   │   │   ├── trade.py        # TradeCreate, TradeResponse, TradeList, TradeFilter
│   │   │   ├── transaction.py  # TransactionCreate, TransactionResponse
│   │   │   ├── price.py        # PriceTick, PriceHistory, CandleData
│   │   │   └── admin.py        # AdminUserUpdate, SystemSettingsUpdate, AuditLog
│   │   │
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── v1/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── router.py   # Aggregate all v1 routers
│   │   │   │   ├── auth.py     # Register, login, refresh, profile, 2FA
│   │   │   │   ├── trading.py  # Place trade, list trades, trade history
│   │   │   │   ├── prices.py   # Live price ticker, historical candles
│   │   │   │   ├── wallet.py   # Balance, deposit, withdraw (internal)
│   │   │   │   └── admin.py    # User CRUD, trade mgmt, settings, audit logs
│   │   │
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── price_service.py    # CoinGecko API client (fetch prices, candles)
│   │   │   ├── trade_service.py    # Trade execution, resolution, P&L calc
│   │   │   ├── wallet_service.py   # Balance management, ledger entries
│   │   │   └── admin_service.py    # Admin CRUD operations
│   │   │
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── decorators.py   # Rate limiting, admin_required decorators
│   │       └── logger.py       # Structured logging setup
│   │
│   ├── celery_tasks/
│   │   ├── __init__.py
│   │   ├── app.py              # Celery app configuration
│   │   └── tasks.py            # Trade expiry resolution task
│   │
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py         # pytest fixtures (db, client, auth)
│       ├── test_auth.py        # 5+ tests: register, login, profile, 2FA
│       ├── test_trading.py     # Tests: place trade, resolve trade
│       └── test_admin.py       # Tests: admin endpoints, user CRUD
│
├── frontend/                   # Next.js 15 + React 19 + TypeScript
│   ├── Dockerfile              # Node.js frontend container
│   ├── next.config.ts          # Next.js config (API proxy, output)
│   ├── tailwind.config.ts      # Tailwind + shadcn theme (dark default)
│   ├── tsconfig.json           # TypeScript strict config
│   ├── components.json         # shadcn/ui configuration
│   ├── package.json            # Dependencies + scripts
│   │
│   ├── app/
│   │   ├── layout.tsx          # Root layout (providers, dark mode, nav)
│   │   ├── page.tsx            # Landing page / redirect to dashboard
│   │   ├── globals.css         # Global styles, Tailwind imports
│   │   ├── (auth)/
│   │   │   ├── login/page.tsx      # Login form
│   │   │   └── register/page.tsx   # Registration form
│   │   ├── dashboard/
│   │   │   └── page.tsx            # User dashboard (balance, performance chart)
│   │   ├── trading/
│   │   │   └── page.tsx            # Main trading UI (IQ Option style)
│   │   ├── profile/
│   │   │   └── page.tsx            # Edit profile, password, 2FA
│   │   └── admin/
│   │       ├── layout.tsx          # Admin layout with sidebar
│   │       ├── page.tsx            # Admin dashboard overview
│   │       ├── users/page.tsx      # User CRUD management
│   │       ├── trades/page.tsx     # Trade management
│   │       ├── transactions/page.tsx # Transaction ledger
│   │       ├── audit-logs/page.tsx   # Audit log viewer
│   │       └── settings/page.tsx     # System settings
│   │
│   ├── components/
│   │   ├── ui/                 # shadcn/ui components (auto-generated)
│   │   ├── trading/
│   │   │   ├── PriceChart.tsx      # Real-time price chart (lightweight)
│   │   │   ├── TradePanel.tsx      # UP/DOWN + stake input
│   │   │   ├── AssetSelector.tsx   # 12 crypto dropdown/grid
│   │   │   ├── TimeframeSelector.tsx # 1m/5m/15m/30m buttons
│   │   │   ├── OpenTrades.tsx      # Active trades list with countdown
│   │   │   └── TradeHistory.tsx    # Past trades table
│   │   ├── layout/
│   │   │   ├── Navbar.tsx          # Top navigation bar
│   │   │   ├── Sidebar.tsx         # Dashboard sidebar
│   │   │   └── MobileNav.tsx       # Mobile bottom nav
│   │   ├── dashboard/
│   │   │   ├── BalanceCard.tsx     # Balance display
│   │   │   ├── PerformanceChart.tsx # Recharts area chart
│   │   │   └── RecentTrades.tsx    # Recent activity table
│   │   └── admin/
│   │       ├── UserTable.tsx       # User management table
│   │       ├── TradeTable.tsx      # Trade management table
│   │       ├── AuditLogTable.tsx   # Audit log viewer
│   │       └── SettingsForm.tsx    # Payout rate editor
│   │
│   ├── hooks/
│   │   ├── useAuth.ts          # Auth state + login/logout/register
│   │   ├── usePrices.ts        # TanStack Query + polling for prices
│   │   ├── useTrades.ts        # Trade placement + history queries
│   │   ├── useWallet.ts        # Balance + transactions
│   │   └── useAdmin.ts         # Admin data fetching
│   │
│   ├── lib/
│   │   ├── api.ts              # Axios instance (baseURL, interceptors)
│   │   ├── utils.ts            # cn() helper, formatters
│   │   └── constants.ts        # 12 cryptos, timeframes, API endpoints
│   │
│   └── types/
│       ├── user.ts             # User type definitions
│       ├── trade.ts            # Trade type definitions
│       ├── price.ts            # Price tick/history types
│       └── index.ts            # Barrel export
│
└── nginx/
    └── nginx.conf              # Reverse proxy: /api → backend, / → frontend

===============================================================================
CONTAINERS (Docker Compose)
===============================================================================
┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────┐
│     nginx    │  │     web      │  │      db      │  │    redis     │  │  celery  │
│    :8080     │→ │   FastAPI    │  │  PostgreSQL  │  │    :6379     │  │  worker  │
│  (reverse    │  │    :8000     │  │    :5432     │  │              │  │          │
│   proxy)     │  │              │  │              │  │  Task queue  │  │  Beat +  │
│              │  │  Next.js UI  │  │  User data   │  │  & cache     │  │  Worker  │
│              │  │    :3000     │  │  Trades      │  │              │  │          │
│              │  │              │  │  Transactions│  │              │  │          │
└──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘  └──────────┘

===============================================================================
DATA FLOW
===============================================================================
1. User → Frontend (Next.js) → Nginx → FastAPI API
2. FastAPI → SQLAlchemy → PostgreSQL (persistent storage)
3. FastAPI → Celery → Redis (async task queue for trade expiry)
4. Celery Worker → FastAPI → PostgreSQL (trade resolution)
5. Frontend → CoinGecko API (public, no key) → Live prices
6. Frontend ← WebSocket/Polling ← FastAPI ← CoinGecko (price feed)

===============================================================================
12 SUPPORTED CRYPTOCURRENCIES → COINGECKO IDs
===============================================================================
BTC → bitcoin      ETH → ethereum     SOL → solana      XRP → ripple
BNB → binancecoin  DOGE → dogecoin   ADA → cardano     AVAX → avalanche-2
TRX → tron         TON → the-open-network  LINK → chainlink  SHIB → shiba-inu

===============================================================================
PAYOUT STRUCTURE (Configurable via admin/settings)
===============================================================================
1 min  → 78% profit (return rate: 1.78x)
5 min  → 85% profit (return rate: 1.85x)
15 min → 90% profit (return rate: 1.90x)
30 min → 92% profit (return rate: 1.92x)

===============================================================================
