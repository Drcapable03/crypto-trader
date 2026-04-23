"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Users, TrendingUp, Clock, DollarSign } from "lucide-react";

export default function AdminDashboardPage() {
  const { data: stats, isLoading } = useQuery({
    queryKey: ["admin-stats"],
    queryFn: async () => {
      const { data } = await api.get("/v1/admin/dashboard");
      return data;
    },
  });

  const statCards = [
    { label: "Total Users", value: stats?.total_users || 0, icon: Users, color: "text-blue-400" },
    { label: "Active Today", value: stats?.active_users_today || 0, icon: TrendingUp, color: "text-green-400" },
    { label: "Trades 24h", value: stats?.total_trades_24h || 0, icon: Clock, color: "text-yellow-400" },
    { label: "Volume 24h", value: `$${(stats?.total_volume_24h || 0).toFixed(0)}`, icon: DollarSign, color: "text-purple-400" },
    { label: "Pending Trades", value: stats?.pending_trades || 0, icon: Clock, color: "text-orange-400" },
  ];

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Admin Dashboard</h1>

      {isLoading ? (
        <p className="text-muted-foreground">Loading...</p>
      ) : (
        <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-4 mb-8">
          {statCards.map((stat) => (
            <Card key={stat.label} className="bg-card">
              <CardContent className="p-4">
                <div className="flex items-center space-x-2 mb-2">
                  <stat.icon className={`h-5 w-5 ${stat.color}`} />
                  <span className="text-xs text-muted-foreground">{stat.label}</span>
                </div>
                <p className="text-2xl font-bold">{stat.value}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      <div className="grid lg:grid-cols-2 gap-6">
        <Card className="bg-card">
          <CardHeader><CardTitle>Quick Actions</CardTitle></CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 gap-3">
              <a href="/admin/users" className="p-4 border border-border rounded-lg hover:bg-accent transition-colors text-center">
                <Users className="h-6 w-6 mx-auto mb-2 text-blue-400" />
                <p className="text-sm font-medium">Manage Users</p>
              </a>
              <a href="/admin/trades" className="p-4 border border-border rounded-lg hover:bg-accent transition-colors text-center">
                <TrendingUp className="h-6 w-6 mx-auto mb-2 text-green-400" />
                <p className="text-sm font-medium">Manage Trades</p>
              </a>
              <a href="/admin/settings" className="p-4 border border-border rounded-lg hover:bg-accent transition-colors text-center">
                <DollarSign className="h-6 w-6 mx-auto mb-2 text-purple-400" />
                <p className="text-sm font-medium">Settings</p>
              </a>
              <a href="/admin/audit-logs" className="p-4 border border-border rounded-lg hover:bg-accent transition-colors text-center">
                <Clock className="h-6 w-6 mx-auto mb-2 text-yellow-400" />
                <p className="text-sm font-medium">Audit Logs</p>
              </a>
            </div>
          </CardContent>
        </Card>

        <Card className="bg-card">
          <CardHeader><CardTitle>System Status</CardTitle></CardHeader>
          <CardContent className="space-y-3">
            <div className="flex justify-between items-center p-3 bg-muted rounded-lg">
              <span className="text-sm">API Status</span>
              <span className="text-xs bg-green-500/20 text-green-400 px-2 py-1 rounded-full">Online</span>
            </div>
            <div className="flex justify-between items-center p-3 bg-muted rounded-lg">
              <span className="text-sm">CoinGecko API</span>
              <span className="text-xs bg-green-500/20 text-green-400 px-2 py-1 rounded-full">Connected</span>
            </div>
            <div className="flex justify-between items-center p-3 bg-muted rounded-lg">
              <span className="text-sm">Celery Worker</span>
              <span className="text-xs bg-green-500/20 text-green-400 px-2 py-1 rounded-full">Running</span>
            </div>
            <div className="flex justify-between items-center p-3 bg-muted rounded-lg">
              <span className="text-sm">Database</span>
              <span className="text-xs bg-green-500/20 text-green-400 px-2 py-1 rounded-full">Connected</span>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
