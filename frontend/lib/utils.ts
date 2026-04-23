import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatCurrency(amount: number): string {
  return new Intl.NumberFormat("en-US", {
    style: "decimal",
    minimumFractionDigits: 2,
    maximumFractionDigits: 8,
  }).format(amount);
}

export function formatPercentage(value: number): string {
  const sign = value >= 0 ? "+" : "";
  return `${sign}${value.toFixed(2)}%`;
}

export function formatDate(date: string | Date): string {
  const d = typeof date === "string" ? new Date(date) : date;
  return new Intl.DateTimeFormat("en-US", {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  }).format(d);
}

export function formatCountdown(seconds: number): string {
  if (seconds <= 0) return "00:00";
  const m = Math.floor(seconds / 60);
  const s = seconds % 60;
  return `${m.toString().padStart(2, "0")}:${s.toString().padStart(2, "0")}`;
}

export function getCryptoColor(symbol: string): string {
  const colors: Record<string, string> = {
    BTC: "#f7931a",
    ETH: "#627eea",
    SOL: "#9945ff",
    XRP: "#23292f",
    BNB: "#f3ba2f",
    DOGE: "#c2a633",
    ADA: "#0033ad",
    AVAX: "#e84142",
    TRX: "#ff060a",
    TON: "#0088cc",
    LINK: "#2a5ada",
    SHIB: "#1c1c1c",
  };
  return colors[symbol.toUpperCase()] || "#888888";
}
