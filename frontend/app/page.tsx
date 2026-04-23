"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import Cookies from "js-cookie";
import { TrendingUp, Shield, Zap, BarChart3 } from "lucide-react";
import { Button } from "@/components/ui/button";
import Link from "next/link";

export default function HomePage() {
  const router = useRouter();

  useEffect(() => {
    const token = Cookies.get("access_token");
    if (token) {
      router.push("/dashboard");
    }
  }, [router]);

  return (
    <div className="min-h-screen bg-background">
      {/* Hero */}
      <div className="max-w-7xl mx-auto px-4 py-20 text-center">
        <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-primary/10 mb-6">
          <TrendingUp className="h-8 w-8 text-primary" />
        </div>
        <h1 className="text-5xl font-bold mb-4">Cryptex</h1>
        <p className="text-xl text-muted-foreground mb-8 max-w-2xl mx-auto">
          Professional simulated crypto binary-options trading platform. Practice with 12 major cryptocurrencies in a risk-free environment.
        </p>
        <div className="flex justify-center space-x-4">
          <Link href="/register">
            <Button size="lg">Get Started</Button>
          </Link>
          <Link href="/login">
            <Button size="lg" variant="outline">Sign In</Button>
          </Link>
        </div>
      </div>

      {/* Features */}
      <div className="max-w-7xl mx-auto px-4 py-16 border-t border-border">
        <div className="grid md:grid-cols-3 gap-8">
          <FeatureCard
            icon={<BarChart3 className="h-6 w-6" />}
            title="12 Cryptocurrencies"
            description="Trade BTC, ETH, SOL, XRP, BNB, DOGE, ADA, AVAX, TRX, TON, LINK, and SHIB with real-time prices from CoinGecko."
          />
          <FeatureCard
            icon={<Zap className="h-6 w-6" />}
            title="Binary Options"
            description="Choose UP or DOWN with flexible timeframes: 1M, 5M, 15M, 30M. Payouts from 78% to 92%."
          />
          <FeatureCard
            icon={<Shield className="h-6 w-6" />}
            title="Risk-Free Trading"
            description="Practice with demo USDT balance. No real money involved. Perfect for learning and strategy testing."
          />
        </div>
      </div>
    </div>
  );
}

function FeatureCard({ icon, title, description }: { icon: React.ReactNode; title: string; description: string }) {
  return (
    <div className="p-6 border border-border rounded-xl bg-card">
      <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center text-primary mb-4">
        {icon}
      </div>
      <h3 className="text-lg font-semibold mb-2">{title}</h3>
      <p className="text-sm text-muted-foreground">{description}</p>
    </div>
  );
}
