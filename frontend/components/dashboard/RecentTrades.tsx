"use client";

import Link from "next/link";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { useTradeHistory } from "@/hooks/useTrades";
import { cn, formatDate, formatCurrency } from "@/lib/utils";
import { ArrowRight } from "lucide-react";

export default function RecentTrades() {
  const { data, isLoading } = useTradeHistory();
  const trades = data?.trades?.slice(0, 5) || [];

  return (
    <Card className="bg-card">
      <CardHeader className="pb-3">
        <CardTitle className="text-lg flex items-center justify-between">
          Recent Trades
          <Link href="/trading">
            <Button variant="ghost" size="sm" className="text-xs">
              View All <ArrowRight className="h-3 w-3 ml-1" />
            </Button>
          </Link>
        </CardTitle>
      </CardHeader>
      <CardContent>
        {isLoading ? (
          <p className="text-sm text-muted-foreground">Loading...</p>
        ) : trades.length === 0 ? (
          <div className="text-center py-6">
            <p className="text-sm text-muted-foreground mb-3">No trades yet</p>
            <Link href="/trading">
              <Button size="sm">Start Trading</Button>
            </Link>
          </div>
        ) : (
          <div className="space-y-2">
            {trades.map((trade: any) => (
              <div
                key={trade.id}
                className="flex items-center justify-between p-2 border border-border rounded-lg"
              >
                <div>
                  <p className="text-sm font-medium">
                    {trade.crypto_symbol}
                    <span className={cn(
                      "ml-2 text-xs",
                      trade.direction === "UP" ? "text-green-400" : "text-red-400"
                    )}>
                      {trade.direction}
                    </span>
                  </p>
                  <p className="text-xs text-muted-foreground">${trade.stake} USDT</p>
                </div>
                <div className="text-right">
                  <Badge
                    variant={
                      trade.status === "won" ? "success" :
                      trade.status === "lost" ? "danger" :
                      trade.status === "pending" ? "warning" : "outline"
                    }
                    className="text-xs"
                  >
                    {trade.status}
                  </Badge>
                  {trade.profit_loss !== null && (
                    <p className={cn(
                      "text-xs mt-1",
                      trade.profit_loss > 0 ? "text-green-400" : "text-red-400"
                    )}>
                      {trade.profit_loss > 0 ? "+" : ""}{formatCurrency(trade.profit_loss)}
                    </p>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
