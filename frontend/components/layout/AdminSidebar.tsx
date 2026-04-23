"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutDashboard, Users, TrendingUp, Receipt, FileText, Settings, ArrowLeft } from "lucide-react";

const adminNav = [
  { href: "/admin", label: "Overview", icon: LayoutDashboard },
  { href: "/admin/users", label: "Users", icon: Users },
  { href: "/admin/trades", label: "Trades", icon: TrendingUp },
  { href: "/admin/transactions", label: "Transactions", icon: Receipt },
  { href: "/admin/audit-logs", label: "Audit Logs", icon: FileText },
  { href: "/admin/settings", label: "Settings", icon: Settings },
];

export default function AdminSidebar() {
  const pathname = usePathname();

  return (
    <div className="hidden lg:flex flex-col w-64 border-r border-border bg-card min-h-screen">
      <div className="p-4 border-b border-border">
        <Link href="/dashboard" className="flex items-center space-x-2 text-muted-foreground hover:text-foreground">
          <ArrowLeft className="h-4 w-4" />
          <span className="text-sm">Back to App</span>
        </Link>
        <h2 className="mt-3 text-lg font-bold">Admin Panel</h2>
      </div>
      <nav className="flex-1 p-3 space-y-1">
        {adminNav.map((item) => (
          <Link
            key={item.href}
            href={item.href}
            className={`flex items-center space-x-3 px-3 py-2.5 rounded-md text-sm font-medium transition-colors ${
              pathname === item.href
                ? "bg-primary/10 text-primary"
                : "text-muted-foreground hover:text-foreground hover:bg-accent"
            }`}
          >
            <item.icon className="h-4 w-4" />
            <span>{item.label}</span>
          </Link>
        ))}
      </nav>
    </div>
  );
}
