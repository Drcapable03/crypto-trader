"use client";

import { useActiveTrades } from "@/hooks/useTrades";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { cn, formatCountdown } from "@/lib/utils";
import { Clock, TrendingUp, TrendingDown } from "lucide-react";

export default function OpenTrades() {
  const { data, isLoading } = useActiveTrades(3000);

  if (isLoading) {
    return (
      <Card className="bg-card">
        <CardHeader><CardTitle className="text-lg">Active Trades</CardTitle></CardHeader>
        <CardContent><p className="text-sm text-muted-foreground">Loading...</p></CardContent>
      </Card>
    );
  }

  const trades = data?.trades || [];

  return (
    <Card className="bg-card">
      <CardHeader className="pb-3">
        <CardTitle className="text-lg flex items-center justify-between">
          <span>Active Trades</span>
          <Badge variant="warning">{trades.length} open</Badge>
        </CardTitle>
      </CardHeader>
      <CardContent>
        {trades.length === 0 ? (
          <p className="text-sm text-muted-foreground text-center py-4">No active trades</p>
        ) : (
          <div className="space-y-3 max-h-[400px] overflow-y-auto">
            {trades.map((trade: any) => (
              <div key={trade.id} className="border border-border rounded-lg p-3 bg-muted/30">
                <div className="flex justify-between items-start mb-2">
                  <div className="flex items-center space-x-2">
                    <span className="font-bold text-sm">{trade.crypto_symbol}</span>
                    <Badge
                      variant={trade.direction === "UP" ? "success" : "danger"}
                      className="text-xs"
                    >
                      {trade.direction === "UP" ? (
                        <TrendingUp className="h-3 w-3 mr-1" />
                      ) : (
                        <TrendingDown className="h-3 w-3 mr-1" />
                      )}
                      {trade.direction}
                    </Badge>
                  </div>
                  <div className="flex items-center text-xs text-muted-foreground">
                    <Clock className="h-3 w-3 mr-1" />
                    {formatCountdown(trade.seconds_remaining || 0)}
                  </div>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-muted-foreground">Entry: ${trade.entry_price?.toLocaleString(undefined, { maximumFractionDigits: 8 })}</span>
                  <span className="font-medium">${trade.stake} USDT</span>
                </div>
                <div className="w-full bg-muted rounded-full h-1.5 mt-2">
                  <div
                    className={cn(
                      "h-1.5 rounded-full transition-all",
                      trade.direction === "UP" ? "bg-green-500" : "bg-red-500"
                    )}
                    style={{
                      width: `${Math.max(0, Math.min(100,
                        100 - ((trade.seconds_remaining || 0) / trade.timeframe_seconds) * 100
                      ))}%`,
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
