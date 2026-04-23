"use client";

import { useState } from "react";
import { ArrowUp, ArrowDown } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useTrades } from "@/hooks/useTrades";
import { TIMEFRAMES, MIN_STAKE, MAX_STAKE } from "@/lib/constants";
import { cn } from "@/lib/utils";

interface TradePanelProps {
  selectedCrypto: string;
  selectedTimeframe: number;
  balance: number;
  onTradePlaced: () => void;
}

export default function TradePanel({ selectedCrypto, selectedTimeframe, balance, onTradePlaced }: TradePanelProps) {
  const [stake, setStake] = useState<number>(100);
  const { placeTrade } = useTrades();

  const currentPayout = TIMEFRAMES.find((t) => t.seconds === selectedTimeframe)?.payout || 78;
  const potentialProfit = stake * (currentPayout / 100);
  const totalReturn = stake + potentialProfit;

  const handleTrade = async (direction: "UP" | "DOWN") => {
    if (stake < MIN_STAKE || stake > MAX_STAKE) return;
    if (stake > balance) return;

    try {
      await placeTrade.mutateAsync({
        crypto_symbol: selectedCrypto,
        direction,
        stake,
        timeframe_seconds: selectedTimeframe,
      });
      onTradePlaced();
    } catch (err: any) {
      alert(err.response?.data?.detail || "Trade failed");
    }
  };

  const isInsufficient = stake > balance;

  return (
    <Card className="bg-card">
      <CardContent className="p-4 space-y-4">
        <div>
          <label className="text-sm font-medium text-muted-foreground mb-2 block">Stake Amount (USDT)</label>
          <div className="flex space-x-2 mb-2">
            {[10, 50, 100, 500, 1000].map((amount) => (
              <button
                key={amount}
                onClick={() => setStake(amount)}
                className={cn(
                  "flex-1 py-2 rounded-md text-xs font-medium border transition-colors",
                  stake === amount
                    ? "border-primary bg-primary/10 text-primary"
                    : "border-border bg-muted hover:bg-accent"
                )}
              >
                ${amount}
              </button>
            ))}
          </div>
          <Input
            type="number"
            value={stake}
            onChange={(e) => setStake(Number(e.target.value))}
            min={MIN_STAKE}
            max={MAX_STAKE}
            className="text-lg font-mono"
          />
          {isInsufficient && (
            <p className="text-xs text-red-400 mt-1">Insufficient balance</p>
          )}
        </div>

        <div className="bg-muted rounded-lg p-3 space-y-1">
          <div className="flex justify-between text-sm">
            <span className="text-muted-foreground">Potential Profit</span>
            <span className="text-green-400 font-medium">+${potentialProfit.toFixed(2)}</span>
          </div>
          <div className="flex justify-between text-sm">
            <span className="text-muted-foreground">Total Return</span>
            <span className="font-medium">${totalReturn.toFixed(2)}</span>
          </div>
          <div className="flex justify-between text-sm">
            <span className="text-muted-foreground">Payout</span>
            <span className="font-medium">{currentPayout}%</span>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-3">
          <Button
            onClick={() => handleTrade("UP")}
            disabled={placeTrade.isPending || isInsufficient}
            className="h-14 text-lg font-bold bg-green-600 hover:bg-green-700 text-white"
          >
            <ArrowUp className="h-5 w-5 mr-2" />
            UP
          </Button>
          <Button
            onClick={() => handleTrade("DOWN")}
            disabled={placeTrade.isPending || isInsufficient}
            className="h-14 text-lg font-bold bg-red-600 hover:bg-red-700 text-white"
          >
            <ArrowDown className="h-5 w-5 mr-2" />
            DOWN
          </Button>
        </div>

        {placeTrade.isPending && (
          <p className="text-xs text-center text-muted-foreground animate-pulse">Placing trade...</p>
        )}
      </CardContent>
    </Card>
  );
}
