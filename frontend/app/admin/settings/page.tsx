"use client";

import { useState, useEffect } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Save } from "lucide-react";

export default function AdminSettingsPage() {
  const queryClient = useQueryClient();
  const { data: settings, isLoading } = useQuery({
    queryKey: ["admin-settings"],
    queryFn: async () => {
      const { data } = await api.get("/v1/admin/settings");
      return data;
    },
  });

  const [payouts, setPayouts] = useState({
    payout_1m: 1.78,
    payout_5m: 1.85,
    payout_15m: 1.90,
    payout_30m: 1.92,
  });
  const [tradingEnabled, setTradingEnabled] = useState(true);

  useEffect(() => {
    if (settings) {
      setPayouts({
        payout_1m: settings.payout_60 || 1.78,
        payout_5m: settings.payout_300 || 1.85,
        payout_15m: settings.payout_900 || 1.90,
        payout_30m: settings.payout_1800 || 1.92,
      });
      setTradingEnabled(settings.trading_enabled !== false);
    }
  }, [settings]);

  const updateSettings = useMutation({
    mutationFn: async () => {
      await api.patch("/v1/admin/settings", {
        ...payouts,
        trading_enabled: tradingEnabled,
      });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin-settings"] });
      alert("Settings saved!");
    },
  });

  if (isLoading) return <p className="text-muted-foreground">Loading...</p>;

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Settings</h1>

      <div className="grid lg:grid-cols-2 gap-6">
        <Card className="bg-card">
          <CardHeader><CardTitle>Payout Rates</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            {[
              { label: "1 Minute", key: "payout_1m", profit: "78%" },
              { label: "5 Minutes", key: "payout_5m", profit: "85%" },
              { label: "15 Minutes", key: "payout_15m", profit: "90%" },
              { label: "30 Minutes", key: "payout_30m", profit: "92%" },
            ].map((tf) => (
              <div key={tf.key} className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium">{tf.label}</p>
                  <p className="text-xs text-muted-foreground">{tf.profit} profit</p>
                </div>
                <Input
                  type="number"
                  step="0.01"
                  min="1"
                  max="5"
                  value={payouts[tf.key as keyof typeof payouts]}
                  onChange={(e) => setPayouts({ ...payouts, [tf.key]: Number(e.target.value) })}
                  className="w-24 text-right"
                />
              </div>
            ))}
            <Button onClick={() => updateSettings.mutate()} disabled={updateSettings.isPending} className="w-full">
              <Save className="h-4 w-4 mr-2" />
              {updateSettings.isPending ? "Saving..." : "Save Payout Rates"}
            </Button>
          </CardContent>
        </Card>

        <Card className="bg-card">
          <CardHeader><CardTitle>System Controls</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between p-4 border border-border rounded-lg">
              <div>
                <p className="text-sm font-medium">Trading Enabled</p>
                <p className="text-xs text-muted-foreground">Allow users to place trades</p>
              </div>
              <button
                onClick={() => { setTradingEnabled(!tradingEnabled); updateSettings.mutate(); }}
                className={`relative w-12 h-6 rounded-full transition-colors ${tradingEnabled ? "bg-green-500" : "bg-gray-500"}`}
              >
                <span className={`absolute top-1 w-4 h-4 rounded-full bg-white transition-transform ${tradingEnabled ? "left-7" : "left-1"}`} />
              </button>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
