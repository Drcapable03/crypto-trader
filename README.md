# Cryptex - Simulated Crypto Binary-Options Trading Platform

A complete, production-ready simulated cryptocurrency binary-options trading platform built with FastAPI + Next.js. Trade 12 major cryptocurrencies with real-time prices from CoinGecko in a completely risk-free demo environment.

## Architecture

```
 cryptex/
 ├── backend/          FastAPI + SQLAlchemy 2.0 + Alembic + Celery
 ├── frontend/         Next.js 15 + React 19 + TypeScript + Tailwind
 ├── nginx/            Reverse proxy
 ├── docker-compose.yml
 └── .env
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.12, FastAPI, SQLAlchemy 2.0, Alembic |
| Frontend | Next.js 15, React 19, TypeScript, Tailwind CSS |
| Database | PostgreSQL 16 |
| Cache/Queue | Redis 7 |
| Tasks | Celery + Celery Beat |
| Auth | JWT (HTTP-only cookies) + bcrypt |
| Prices | CoinGecko Free API (no key needed) |
| Tests | pytest + Playwright |
| Deploy | Docker Compose |

## Quick Start

### Prerequisites
- Docker & Docker Compose
- OR: Python 3.12 + Node.js 20 + PostgreSQL + Redis

### Run with Docker Compose (Recommended)

```bash
git clone <repo-url>
cd crypto-trader

# Copy and edit environment
cp .env.example .env

# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f api
docker-compose logs -f celery-worker

# Stop
docker-compose down
```

### Access Points

| Service | URL | Description |
|---------|-----|-------------|
| Frontend | http://localhost:8080 | Main app (via nginx) |
| API Docs | http://localhost:8000/api/docs | FastAPI auto-docs |
| API | http://localhost:8000 | Direct API access |
| Frontend Dev | http://localhost:3000 | Next.js dev server |

### Default Accounts

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@cryptex.local | admin123 |
| Demo | alice@demo.com | demo123 |
| Demo | bob@demo.com | demo123 |

## 12 Supported Cryptocurrencies

| Symbol | Name | Symbol | Name |
|--------|------|--------|------|
| BTC | Bitcoin | ETH | Ethereum |
| SOL | Solana | XRP | XRP |
| BNB | BNB | DOGE | Dogecoin |
| ADA | Cardano | AVAX | Avalanche |
| TRX | TRON | TON | Toncoin |
| LINK | Chainlink | SHIB | Shiba Inu |

## Trading Mechanics

- **Timeframes**: 1M (78%), 5M (85%), 15M (90%), 30M (92%) - payout profit
- **Direction**: UP (price will rise) or DOWN (price will fall)
- **Stake**: $1 to $10,000 USDT from your demo balance
- **Resolution**: Automatic price comparison at expiry via Celery
- **Win**: Return = Stake * Payout Rate (e.g., $100 * 1.78 = $178)
- **Loss**: Lose the staked amount

## API Endpoints

### Authentication
```
POST /api/v1/auth/register       - Register new account
POST /api/v1/auth/login          - Login
POST /api/v1/auth/refresh        - Refresh token
GET  /api/v1/auth/me             - Get profile
PATCH /api/v1/auth/me            - Update profile
POST /api/v1/auth/change-password
POST /api/v1/auth/2fa/setup
POST /api/v1/auth/2fa/verify
```

### Trading
```
POST /api/v1/trades/place        - Place binary option trade
GET  /api/v1/trades/history      - Trade history (filterable)
GET  /api/v1/trades/active       - Active/pending trades
GET  /api/v1/trades/config       - Trading configuration
```

### Prices
```
GET /api/v1/prices/current       - All 12 crypto prices
GET /api/v1/prices/{symbol}      - Single crypto price
GET /api/v1/prices/{symbol}/history?days=N
```

### Wallet
```
GET  /api/v1/wallet/balance      - All balances
GET  /api/v1/wallet/transactions - Transaction history
POST /api/v1/wallet/deposit      - Demo deposit
POST /api/v1/wallet/withdraw     - Withdrawal
POST /api/v1/wallet/fund         - Admin: fund account
```

### Admin
```
GET  /api/v1/admin/dashboard     - Dashboard stats
GET  /api/v1/admin/users         - List users (CRUD)
POST /api/v1/admin/users         - Create user
PATCH /api/v1/admin/users/{id}   - Update user
DELETE /api/v1/admin/users/{id}  - Delete user
GET  /api/v1/admin/trades        - All trades
PATCH /api/v1/admin/trades/{id}  - Modify trade
GET  /api/v1/admin/transactions  - All transactions
GET  /api/v1/admin/settings      - System settings
PATCH /api/v1/admin/settings     - Update settings
GET  /api/v1/admin/audit-logs    - Audit trail
```

## Running Tests

### Backend (pytest)
```bash
cd backend
pip install -r requirements.txt
pytest -v
```

### Frontend (Playwright)
```bash
cd frontend
npm install
npx playwright install
npx playwright test
```

## Development (without Docker)

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Set up PostgreSQL and Redis, update .env
# Run migrations
alembic upgrade head

# Seed data
python seed.py

# Start server
python run.py

# In another terminal, start Celery
celery -A celery_tasks.app worker --loglevel=info
celery -A celery_tasks.app beat --loglevel=info
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Project Structure

```
crypto-trader/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app entry
│   │   ├── config.py            # Settings from env
│   │   ├── database.py          # SQLAlchemy setup
│   │   ├── security.py          # JWT, bcrypt, TOTP
│   │   ├── dependencies.py      # Auth deps
│   │   ├── core/
│   │   │   └── constants.py     # 12 cryptos, payouts
│   │   ├── models/
│   │   │   ├── user.py          # User + balances
│   │   │   ├── trade.py         # Binary option trades
│   │   │   ├── transaction.py   # Balance ledger
│   │   │   ├── audit_log.py     # Admin audit trail
│   │   │   └── system_setting.py
│   │   ├── schemas/
│   │   │   ├── user.py          # Pydantic schemas
│   │   │   ├── trade.py
│   │   │   ├── price.py
│   │   │   ├── transaction.py
│   │   │   └── admin.py
│   │   ├── api/v1/
│   │   │   ├── router.py        # Route aggregation
│   │   │   ├── auth.py          # Auth endpoints
│   │   │   ├── trading.py       # Trade endpoints
│   │   │   ├── prices.py        # Price endpoints
│   │   │   ├── wallet.py        # Balance endpoints
│   │   │   └── admin.py         # Admin endpoints
│   │   ├── services/
│   │   │   ├── price_service.py # CoinGecko client
│   │   │   ├── trade_service.py # Trade execution
│   │   │   ├── wallet_service.py
│   │   │   └── admin_service.py
│   │   └── utils/
│   ├── celery_tasks/
│   │   ├── app.py               # Celery config
│   │   └── tasks.py             # Trade resolution
│   ├── alembic/                 # Database migrations
│   ├── tests/                   # pytest suite
│   ├── seed.py                  # Demo data
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── app/                     # Next.js App Router
│   │   ├── page.tsx             # Landing
│   │   ├── layout.tsx           # Root layout
│   │   ├── dashboard/page.tsx
│   │   ├── trading/page.tsx
│   │   ├── profile/page.tsx
│   │   ├── (auth)/login/page.tsx
│   │   ├── (auth)/register/page.tsx
│   │   └── admin/               # Admin pages
│   ├── components/
│   │   ├── ui/                  # shadcn/ui components
│   │   ├── layout/              # Navbar, Sidebar
│   │   ├── trading/             # Trading UI
│   │   ├── dashboard/           # Dashboard cards
│   │   └── admin/               # Admin tables
│   ├── hooks/                   # React Query hooks
│   ├── lib/                     # Utils, API client
│   ├── types/                   # TypeScript types
│   ├── tests/                   # Playwright tests
│   ├── Dockerfile
│   └── next.config.ts
├── nginx/
│   └── nginx.conf               # Reverse proxy
├── docker-compose.yml
├── .env.example
├── playwright.config.ts
└── README.md
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| DATABASE_URL | postgresql+asyncpg://... | Async DB connection |
| SYNC_DATABASE_URL | postgresql://... | Sync DB (Celery) |
| REDIS_URL | redis://redis:6379/0 | Redis connection |
| CELERY_BROKER_URL | redis://redis:6379/1 | Celery broker |
| CELERY_RESULT_BACKEND | redis://redis:6379/2 | Celery results |
| JWT_SECRET | (change me) | JWT signing key |
| SECRET_KEY | (change me) | App secret |
| ADMIN_EMAIL | admin@cryptex.local | Admin email |
| ADMIN_PASSWORD | admin123 | Admin password |
| NEXT_PUBLIC_API_URL | http://api:8000 | API URL for frontend |
| ALLOWED_ORIGINS | localhost origins | CORS origins |

## Security Features

- JWT with HTTP-only cookies
- bcrypt password hashing
- Rate limiting ready
- CORS configured
- Security headers (X-Frame-Options, CSP, etc.)
- Input validation with Pydantic
- SQL injection prevention (SQLAlchemy ORM)
- Admin action audit logging

## License

This is a simulation/educational platform. No real cryptocurrency or fiat transactions are processed. All balances are demo/internal only.
