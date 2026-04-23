"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { formatCurrency } from "@/lib/utils";
import { Wallet, TrendingUp, TrendingDown } from "lucide-react";

interface BalanceCardProps {
  balance: number;
  todayChange?: number;
  openTrades?: number;
}

export default function BalanceCard({ balance, todayChange = 0, openTrades = 0 }: BalanceCardProps) {
  const isPositive = todayChange >= 0;

  return (
    <Card className="bg-card">
      <CardHeader className="pb-2">
        <CardTitle className="text-sm font-medium text-muted-foreground flex items-center">
          <Wallet className="h-4 w-4 mr-2" />
          USDT Balance
        </CardTitle>
      </CardHeader>
      <CardContent>
        <p className="text-3xl font-bold">${formatCurrency(balance)}</p>
        <div className="flex items-center justify-between mt-2">
          <div className="flex items-center">
            {isPositive ? (
              <TrendingUp className="h-4 w-4 text-green-400 mr-1" />
            ) : (
              <TrendingDown className="h-4 w-4 text-red-400 mr-1" />
            )}
            <span className={`text-sm ${isPositive ? "text-green-400" : "text-red-400"}`}>
              {isPositive ? "+" : ""}{formatCurrency(todayChange)} today
            </span>
          </div>
          {openTrades > 0 && (
            <Badge variant="warning" className="text-xs">{openTrades} open trades</Badge>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
