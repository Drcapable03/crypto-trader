"use client";

import { useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { PriceData } from "@/types";

async function fetchPrices(): Promise<Record<string, PriceData>> {
  const { data } = await api.get("/v1/prices/current");
  return data.prices;
}

export function usePrices(pollingInterval = 5000) {
  return useQuery({
    queryKey: ["prices"],
    queryFn: fetchPrices,
    refetchInterval: pollingInterval,
    staleTime: 3000,
  });
}

export function usePrice(symbol: string, pollingInterval = 5000) {
  return useQuery({
    queryKey: ["price", symbol],
    queryFn: async () => {
      const { data } = await api.get(`/v1/prices/${symbol}`);
      return data;
    },
    refetchInterval: pollingInterval,
    enabled: !!symbol,
  });
}

export async function fetchPriceHistory(symbol: string, days: number = 1) {
  const { data } = await api.get(`/v1/prices/${symbol}/history?days=${days}`);
  return data;
}
