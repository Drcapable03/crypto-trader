"use client";

import { TIMEFRAMES } from "@/lib/constants";
import { cn } from "@/lib/utils";

interface TimeframeSelectorProps {
  selected: number;
  onSelect: (seconds: number) => void;
}

export default function TimeframeSelector({ selected, onSelect }: TimeframeSelectorProps) {
  return (
    <div className="flex space-x-2">
      {TIMEFRAMES.map((tf) => (
        <button
          key={tf.seconds}
          onClick={() => onSelect(tf.seconds)}
          className={cn(
            "flex-1 py-3 px-2 rounded-lg border text-center transition-all",
            selected === tf.seconds
              ? "border-primary bg-primary/10 ring-1 ring-primary"
              : "border-border bg-card hover:bg-accent"
          )}
        >
          <p className="text-sm font-bold">{tf.label}</p>
          <p className="text-xs text-muted-foreground">{tf.payout}%</p>
        </button>
      ))}
    </div>
  );
}
