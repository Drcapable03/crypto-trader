"use client";

import { useEffect, useState, useMemo } from "react";
import {
  LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, Area, AreaChart,
} from "recharts";
import { Card, CardContent } from "@/components/ui/card";

interface PriceChartProps {
  symbol: string;
  prices?: Record<string, any>;
}

export default function PriceChart({ symbol, prices }: PriceChartProps) {
  const [history, setHistory] = useState<any[]>([]);

  useEffect(() => {
    // Generate simulated chart data based on current price
    if (prices?.[symbol]) {
      const currentPrice = prices[symbol].price_usd;
      const data = generateMockHistory(currentPrice);
      setHistory(data);
    }
  }, [symbol, prices]);

  const currentPrice = prices?.[symbol]?.price_usd || 0;
  const change24h = prices?.[symbol]?.change_24h || 0;
  const isUp = change24h >= 0;

  return (
    <Card className="bg-card">
      <CardContent className="p-4">
        <div className="flex justify-between items-start mb-4">
          <div>
            <h3 className="text-2xl font-bold">${currentPrice.toLocaleString(undefined, { maximumFractionDigits: 8 })}</h3>
            <p className={`text-sm font-medium ${isUp ? "text-green-400" : "text-red-400"}`}>
              {isUp ? "+" : ""}{change24h.toFixed(2)}% (24h)
            </p>
          </div>
          <div className="text-right">
            <p className="text-xs text-muted-foreground">Volume 24h</p>
            <p className="text-sm font-medium">
              ${(prices?.[symbol]?.volume_24h / 1e6 || 0).toFixed(1)}M
            </p>
          </div>
        </div>

        <div className="h-[280px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={history}>
              <defs>
                <linearGradient id="priceGradient" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={isUp ? "#22c55e" : "#ef4444"} stopOpacity={0.3} />
                  <stop offset="95%" stopColor={isUp ? "#22c55e" : "#ef4444"} stopOpacity={0} />
                </linearGradient>
              </defs>
              <XAxis dataKey="time" hide />
              <YAxis domain={["auto", "auto"]} hide />
              <Tooltip
                contentStyle={{
                  backgroundColor: "hsl(var(--card))",
                  border: "1px solid hsl(var(--border))",
                  borderRadius: "8px",
                }}
                formatter={(value: number) => [`$${value.toLocaleString()}`, "Price"]}
              />
              <Area
                type="monotone"
                dataKey="price"
                stroke={isUp ? "#22c55e" : "#ef4444"}
                fill="url(#priceGradient)"
                strokeWidth={2}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </CardContent>
    </Card>
  );
}

function generateMockHistory(currentPrice: number) {
  const points = 60;
  const volatility = currentPrice * 0.002;
  const data = [];
  let price = currentPrice * (1 - (Math.random() - 0.5) * 0.02);

  for (let i = 0; i < points; i++) {
    price = price + (Math.random() - 0.5) * volatility;
    data.push({
      time: i,
      price: Math.max(0.000001, price),
    });
  }

  // Ensure last point aligns with current price
  data[data.length - 1].price = currentPrice;
  return data;
}
