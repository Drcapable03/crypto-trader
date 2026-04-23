"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";

export function useBalance(pollingInterval = 5000) {
  return useQuery({
    queryKey: ["balance"],
    queryFn: async () => {
      const { data } = await api.get("/v1/wallet/balance");
      return data;
    },
    refetchInterval: pollingInterval,
  });
}

export function useTransactions() {
  return useQuery({
    queryKey: ["transactions"],
    queryFn: async () => {
      const { data } = await api.get("/v1/wallet/transactions");
      return data;
    },
  });
}
