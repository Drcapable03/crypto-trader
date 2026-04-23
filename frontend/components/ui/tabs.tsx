"use client";

import * as React from "react";
import { cn } from "@/lib/utils";

const TabsContext = React.createContext<{
  value: string;
  onValueChange: (value: string) => void;
} | null>(null);

function useTabs() {
  const ctx = React.useContext(TabsContext);
  if (!ctx) throw new Error("Must be used within Tabs");
  return ctx;
}

export function Tabs({ children, defaultValue, value, onValueChange }: {
  children: React.ReactNode;
  defaultValue?: string;
  value?: string;
  onValueChange?: (value: string) => void;
}) {
  const [internal, setInternal] = React.useState(defaultValue || "");
  const current = value !== undefined ? value : internal;
  const handle = (v: string) => { onValueChange?.(v); if (value === undefined) setInternal(v); };
  return (
    <TabsContext.Provider value={{ value: current, onValueChange: handle }}>
      {children}
    </TabsContext.Provider>
  );
}

export const TabsList = React.forwardRef<HTMLDivElement, React.HTMLAttributes<HTMLDivElement>>(
  ({ className, ...props }, ref) => (
    <div ref={ref} className={cn("inline-flex h-10 items-center justify-center rounded-md bg-muted p-1 text-muted-foreground", className)} {...props} />
  )
);
TabsList.displayName = "TabsList";

export function TabsTrigger({ value, children, className }: { value: string; children: React.ReactNode; className?: string }) {
  const { value: sel, onValueChange } = useTabs();
  const active = sel === value;
  return (
    <button onClick={() => onValueChange(value)}
      className={cn("inline-flex items-center justify-center rounded-sm px-3 py-1.5 text-sm font-medium transition-all",
        active ? "bg-background text-foreground shadow-sm" : "hover:text-foreground", className)}>
      {children}
    </button>
  );
}

export function TabsContent({ value, children, className }: { value: string; children: React.ReactNode; className?: string }) {
  const { value: sel } = useTabs();
  if (sel !== value) return null;
  return <div className={cn("mt-2", className)}>{children}</div>;
}
