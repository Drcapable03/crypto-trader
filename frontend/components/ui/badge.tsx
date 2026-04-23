import * as React from "react";
import { cn } from "@/lib/utils";

interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: "default" | "success" | "danger" | "outline" | "warning";
}

function Badge({ className, variant = "default", ...props }: BadgeProps) {
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold transition-colors",
        variant === "default" && "bg-primary/10 text-primary",
        variant === "success" && "bg-green-500/20 text-green-400 border border-green-500/30",
        variant === "danger" && "bg-red-500/20 text-red-400 border border-red-500/30",
        variant === "warning" && "bg-yellow-500/20 text-yellow-400 border border-yellow-500/30",
        variant === "outline" && "text-foreground border border-input",
        className
      )}
      {...props}
    />
  );
}
export { Badge };
