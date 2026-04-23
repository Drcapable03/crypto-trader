"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Trade } from "@/types";

interface PlaceTradeData {
  crypto_symbol: string;
  direction: "UP" | "DOWN";
  stake: number;
  timeframe_seconds: number;
}

export function useTrades() {
  const queryClient = useQueryClient();

  const placeTrade = useMutation({
    mutationFn: async (data: PlaceTradeData) => {
      const response = await api.post("/v1/trades/place", data);
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["trades"] });
      queryClient.invalidateQueries({ queryKey: ["active-trades"] });
      queryClient.invalidateQueries({ queryKey: ["balance"] });
    },
  });

  return { placeTrade };
}

export function useTradeHistory(status?: string) {
  return useQuery({
    queryKey: ["trades", status],
    queryFn: async () => {
      const params = status ? `?status=${status}` : "";
      const { data } = await api.get(`/v1/trades/history${params}`);
      return data;
    },
  });
}

export function useActiveTrades(pollingInterval = 3000) {
  return useQuery({
    queryKey: ["active-trades"],
    queryFn: async () => {
      const { data } = await api.get("/v1/trades/active");
      return data;
    },
    refetchInterval: pollingInterval,
  });
}

export function useTradingConfig() {
  return useQuery({
    queryKey: ["trading-config"],
    queryFn: async () => {
      const { data } = await api.get("/v1/trades/config");
      return data;
    },
  });
}
