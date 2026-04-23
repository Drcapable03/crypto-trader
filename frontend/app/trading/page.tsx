"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import Cookies from "js-cookie";
import { usePrices } from "@/hooks/usePrices";
import { useBalance } from "@/hooks/useWallet";
import { useTradingConfig } from "@/hooks/useTrades";
import PriceChart from "@/components/trading/PriceChart";
import TradePanel from "@/components/trading/TradePanel";
import AssetSelector from "@/components/trading/AssetSelector";
import TimeframeSelector from "@/components/trading/TimeframeSelector";
import OpenTrades from "@/components/trading/OpenTrades";
import TradeHistory from "@/components/trading/TradeHistory";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";

export default function TradingPage() {
  const router = useRouter();
  const [selectedCrypto, setSelectedCrypto] = useState("BTC");
  const [selectedTimeframe, setSelectedTimeframe] = useState(60);
  const [refreshKey, setRefreshKey] = useState(0);

  const { data: prices, isLoading: pricesLoading } = usePrices();
  const { data: balance, refetch: refetchBalance } = useBalance();
  const { data: config } = useTradingConfig();

  useEffect(() => {
    const token = Cookies.get("access_token");
    if (!token) router.push("/login");
  }, [router]);

  const handleTradePlaced = () => {
    refetchBalance();
    setRefreshKey((k) => k + 1);
  };

  const usdtBalance = balance?.USDT || 0;

  return (
    <div className="max-w-7xl mx-auto px-4 py-6">
      <h1 className="text-2xl font-bold mb-6">Trading</h1>

      <div className="grid lg:grid-cols-3 gap-6">
        {/* Main Trading Area */}
        <div className="lg:col-span-2 space-y-4">
          {/* Asset & Timeframe */}
          <div className="space-y-3">
            <h3 className="text-sm font-medium text-muted-foreground">Select Asset</h3>
            <AssetSelector
              selected={selectedCrypto}
              onSelect={setSelectedCrypto}
              prices={prices}
            />
            <h3 className="text-sm font-medium text-muted-foreground mt-4">Timeframe</h3>
            <TimeframeSelector
              selected={selectedTimeframe}
              onSelect={setSelectedTimeframe}
            />
          </div>

          {/* Chart */}
          <PriceChart symbol={selectedCrypto} prices={prices} />
        </div>

        {/* Trade Panel */}
        <div className="space-y-4">
          <TradePanel
            selectedCrypto={selectedCrypto}
            selectedTimeframe={selectedTimeframe}
            balance={usdtBalance}
            onTradePlaced={handleTradePlaced}
          />

          <Tabs defaultValue="active">
            <TabsList className="w-full">
              <TabsTrigger value="active">Active</TabsTrigger>
              <TabsTrigger value="history">History</TabsTrigger>
            </TabsList>
            <TabsContent value="active">
              <OpenTrades />
            </TabsContent>
            <TabsContent value="history">
              <TradeHistory />
            </TabsContent>
          </Tabs>
        </div>
      </div>
    </div>
  );
}
