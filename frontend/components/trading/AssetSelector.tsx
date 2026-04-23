"use client";

import { CRYPTO_MAP } from "@/lib/constants";
import { cn, getCryptoColor } from "@/lib/utils";

interface AssetSelectorProps {
  selected: string;
  onSelect: (symbol: string) => void;
  prices?: Record<string, any>;
}

export default function AssetSelector({ selected, onSelect, prices }: AssetSelectorProps) {
  return (
    <div className="grid grid-cols-3 sm:grid-cols-4 gap-2">
      {Object.entries(CRYPTO_MAP).map(([symbol, info]) => {
        const price = prices?.[symbol];
        const change = price?.change_24h;
        const isSelected = selected === symbol;
        const color = getCryptoColor(symbol);

        return (
          <button
            key={symbol}
            onClick={() => onSelect(symbol)}
            className={cn(
              "relative p-3 rounded-lg border text-left transition-all",
              isSelected
                ? "border-primary bg-primary/10 ring-1 ring-primary"
                : "border-border bg-card hover:bg-accent"
            )}
          >
            <div className="flex items-center space-x-2 mb-1">
              <div className="w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold text-white"
                style={{ backgroundColor: color }}>
                {symbol.slice(0, 2)}
              </div>
              <div>
                <p className="text-sm font-semibold">{symbol}</p>
                <p className="text-xs text-muted-foreground">{info.name}</p>
              </div>
            </div>
            {price && (
              <div>
                <p className="text-sm font-mono">${price.price_usd?.toLocaleString(undefined, {maximumFractionDigits: 6})}</p>
                {change !== undefined && (
                  <p className={cn("text-xs", change >= 0 ? "text-green-400" : "text-red-400")}>
                    {change >= 0 ? "+" : ""}{change?.toFixed(2)}%
                  </p>
                )}
              </div>
            )}
          </button>
        );
      })}
    </div>
  );
}
