export interface User {
  id: string;
  email: string;
  first_name: string | null;
  last_name: string | null;
  full_name: string;
  avatar_url: string | null;
  usdt_balance: number;
  role: string;
  is_active: boolean;
  totp_enabled: boolean;
  created_at: string;
  last_login: string | null;
}

export interface Trade {
  id: string;
  crypto_symbol: string;
  direction: "UP" | "DOWN";
  stake: number;
  timeframe_seconds: number;
  payout_rate: number;
  entry_price: number;
  exit_price: number | null;
  started_at: string;
  expires_at: string;
  resolved_at: string | null;
  status: "pending" | "won" | "lost" | "cancelled";
  profit_loss: number | null;
  seconds_remaining?: number;
}

export interface Transaction {
  id: string;
  type: string;
  amount: number;
  currency: string;
  balance_before: number;
  balance_after: number;
  description: string | null;
  created_at: string;
}

export interface PriceData {
  symbol: string;
  coingecko_id: string;
  name: string;
  price_usd: number;
  change_24h: number | null;
  volume_24h: number | null;
  market_cap: number | null;
  last_updated: string;
}

export interface AuditLog {
  id: string;
  admin_id: string | null;
  action: string;
  entity_type: string;
  entity_id: string | null;
  details_before: string | null;
  details_after: string | null;
  created_at: string;
}
