export const CRYPTO_MAP = {
  BTC: { id: "bitcoin", name: "Bitcoin", symbol: "BTC" },
  ETH: { id: "ethereum", name: "Ethereum", symbol: "ETH" },
  SOL: { id: "solana", name: "Solana", symbol: "SOL" },
  XRP: { id: "ripple", name: "XRP", symbol: "XRP" },
  BNB: { id: "binancecoin", name: "BNB", symbol: "BNB" },
  DOGE: { id: "dogecoin", name: "Dogecoin", symbol: "DOGE" },
  ADA: { id: "cardano", name: "Cardano", symbol: "ADA" },
  AVAX: { id: "avalanche-2", name: "Avalanche", symbol: "AVAX" },
  TRX: { id: "tron", name: "TRON", symbol: "TRX" },
  TON: { id: "the-open-network", name: "Toncoin", symbol: "TON" },
  LINK: { id: "chainlink", name: "Chainlink", symbol: "LINK" },
  SHIB: { id: "shiba-inu", name: "Shiba Inu", symbol: "SHIB" },
} as const;

export type CryptoSymbol = keyof typeof CRYPTO_MAP;

export const TIMEFRAMES = [
  { seconds: 60, label: "1M", name: "1 minute", payout: 78 },
  { seconds: 300, label: "5M", name: "5 minutes", payout: 85 },
  { seconds: 900, label: "15M", name: "15 minutes", payout: 90 },
  { seconds: 1800, label: "30M", name: "30 minutes", payout: 92 },
];

export const MIN_STAKE = 1;
export const MAX_STAKE = 10000;
export const DEFAULT_STAKE = 100;
