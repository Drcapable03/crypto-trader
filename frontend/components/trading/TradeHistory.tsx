"use client";

import { useState } from "react";
import { useTradeHistory } from "@/hooks/useTrades";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { cn, formatDate, formatCurrency } from "@/lib/utils";
import { TrendingUp, TrendingDown } from "lucide-react";

export default function TradeHistory() {
  const [filter, setFilter] = useState<string>("all");
  const statusFilter = filter === "all" ? undefined : filter;
  const { data, isLoading } = useTradeHistory(statusFilter);

  const tabs = [
    { value: "all", label: "All" },
    { value: "pending", label: "Pending" },
    { value: "won", label: "Won" },
    { value: "lost", label: "Lost" },
  ];

  return (
    <Card className="bg-card">
      <CardHeader className="pb-3">
        <CardTitle className="text-lg">Trade History</CardTitle>
        <Tabs value={filter} onValueChange={setFilter}>
          <TabsList className="mt-2">
            {tabs.map((t) => (
              <TabsTrigger key={t.value} value={t.value}>{t.label}</TabsTrigger>
            ))}
          </TabsList>
        </Tabs>
      </CardHeader>
      <CardContent>
        {isLoading ? (
          <p className="text-sm text-muted-foreground">Loading...</p>
        ) : data?.trades?.length === 0 ? (
          <p className="text-sm text-muted-foreground text-center py-4">No trades yet</p>
        ) : (
          <div className="space-y-2 max-h-[400px] overflow-y-auto">
            {data?.trades?.map((trade: any) => (
              <div
                key={trade.id}
                className="flex items-center justify-between p-3 border border-border rounded-lg hover:bg-muted/50 transition-colors"
              >
                <div className="flex items-center space-x-3">
                  <div className={cn(
                    "w-8 h-8 rounded-full flex items-center justify-center",
                    trade.direction === "UP" ? "bg-green-500/20" : "bg-red-500/20"
                  )}>
                    {trade.direction === "UP" ? (
                      <TrendingUp className="h-4 w-4 text-green-400" />
                    ) : (
                      <TrendingDown className="h-4 w-4 text-red-400" />
                    )}
                  </div>
                  <div>
                    <p className="text-sm font-medium">{trade.crypto_symbol}</p>
                    <p className="text-xs text-muted-foreground">
                      {formatDate(trade.started_at)}
                    </p>
                  </div>
                </div>
                <div className="text-right">
                  <Badge
                    variant={
                      trade.status === "won"
                        ? "success"
                        : trade.status === "lost"
                        ? "danger"
                        : trade.status === "pending"
                        ? "warning"
                        : "outline"
                    }
                    className="text-xs"
                  >
                    {trade.status}
                  </Badge>
                  {trade.profit_loss !== null && (
                    <p className={cn(
                      "text-xs font-medium mt-1",
                      trade.profit_loss > 0 ? "text-green-400" : trade.profit_loss < 0 ? "text-red-400" : "text-muted-foreground"
                    )}>
                      {trade.profit_loss > 0 ? "+" : ""}
                      {formatCurrency(trade.profit_loss)} USDT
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
