"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import Cookies from "js-cookie";
import { useBalance } from "@/hooks/useWallet";
import { useActiveTrades } from "@/hooks/useTrades";
import BalanceCard from "@/components/dashboard/BalanceCard";
import PerformanceChart from "@/components/dashboard/PerformanceChart";
import RecentTrades from "@/components/dashboard/RecentTrades";
import OpenTrades from "@/components/trading/OpenTrades";
import { TrendingUp, Activity, DollarSign, BarChart3 } from "lucide-react";

export default function DashboardPage() {
  const router = useRouter();
  const { data: balance, isLoading: balanceLoading } = useBalance();
  const { data: activeData } = useActiveTrades();

  useEffect(() => {
    const token = Cookies.get("access_token");
    if (!token) router.push("/login");
  }, [router]);

  const usdtBalance = balance?.USDT || 0;
  const openCount = activeData?.total || 0;

  const stats = [
    { label: "Total Trades", value: "24", icon: BarChart3 },
    { label: "Win Rate", value: "58%", icon: TrendingUp },
    { label: "Net P&L", value: "+$1,240", icon: DollarSign },
    { label: "Active", value: String(openCount), icon: Activity },
  ];

  return (
    <div className="max-w-7xl mx-auto px-4 py-6">
      <h1 className="text-2xl font-bold mb-6">Dashboard</h1>

      {/* Stats Row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        {stats.map((stat) => (
          <div key={stat.label} className="border border-border rounded-lg p-4 bg-card">
            <div className="flex items-center space-x-2 text-muted-foreground mb-1">
              <stat.icon className="h-4 w-4" />
              <span className="text-xs">{stat.label}</span>
            </div>
            <p className="text-xl font-bold">{stat.value}</p>
          </div>
        ))}
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        {/* Main Column */}
        <div className="lg:col-span-2 space-y-6">
          <BalanceCard
            balance={usdtBalance}
            todayChange={120.5}
            openTrades={openCount}
          />
          <PerformanceChart />
          <RecentTrades />
        </div>

        {/* Side Column */}
        <div>
          <OpenTrades />
        </div>
      </div>
    </div>
  );
}
