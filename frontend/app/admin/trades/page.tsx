"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Table, TableHeader, TableRow, TableHead, TableCell, TableBody } from "@/components/ui/table";
import { Select, SelectItem } from "@/components/ui/select";
import { Button } from "@/components/ui/button";
import { formatDate, formatCurrency } from "@/lib/utils";
import { TrendingUp, TrendingDown } from "lucide-react";

export default function AdminTradesPage() {
  const [status, setStatus] = useState("");
  const [page, setPage] = useState(1);

  const { data, isLoading } = useQuery({
    queryKey: ["admin-trades", status, page],
    queryFn: async () => {
      const params = new URLSearchParams();
      if (status) params.append("status", status);
      params.append("page", String(page));
      const { data } = await api.get(`/v1/admin/trades?${params}`);
      return data;
    },
  });

  const statusOptions = [
    { value: "", label: "All Statuses" },
    { value: "pending", label: "Pending" },
    { value: "won", label: "Won" },
    { value: "lost", label: "Lost" },
    { value: "cancelled", label: "Cancelled" },
  ];

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold">Trades</h1>
        <Select value={status} onValueChange={setStatus}>
          {statusOptions.map((o) => <SelectItem key={o.value} value={o.value}>{o.label}</SelectItem>)}
        </Select>
      </div>

      <Card className="bg-card">
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Asset</TableHead>
                <TableHead>Direction</TableHead>
                <TableHead>Stake</TableHead>
                <TableHead>Entry</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>P/L</TableHead>
                <TableHead>Time</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isLoading ? (
                <TableRow><TableCell colSpan={7} className="text-center py-8">Loading...</TableCell></TableRow>
              ) : data?.trades?.length === 0 ? (
                <TableRow><TableCell colSpan={7} className="text-center py-8">No trades</TableCell></TableRow>
              ) : (
                data?.trades?.map((trade: any) => (
                  <TableRow key={trade.id}>
                    <TableCell className="font-medium">{trade.crypto_symbol}</TableCell>
                    <TableCell>
                      <span className={`flex items-center text-xs ${trade.direction === "UP" ? "text-green-400" : "text-red-400"}`}>
                        {trade.direction === "UP" ? <TrendingUp className="h-3 w-3 mr-1" /> : <TrendingDown className="h-3 w-3 mr-1" />}
                        {trade.direction}
                      </span>
                    </TableCell>
                    <TableCell>${formatCurrency(trade.stake)}</TableCell>
                    <TableCell className="text-xs text-muted-foreground">${formatCurrency(trade.entry_price)}</TableCell>
                    <TableCell>
                      <Badge variant={
                        trade.status === "won" ? "success" :
                        trade.status === "lost" ? "danger" :
                        trade.status === "pending" ? "warning" : "outline"
                      } className="text-xs">{trade.status}</Badge>
                    </TableCell>
                    <TableCell className={`text-xs ${
                      trade.profit_loss > 0 ? "text-green-400" :
                      trade.profit_loss < 0 ? "text-red-400" : "text-muted-foreground"
                    }`}>
                      {trade.profit_loss ? `${trade.profit_loss > 0 ? "+" : ""}${formatCurrency(trade.profit_loss)}` : "—"}
                    </TableCell>
                    <TableCell className="text-xs text-muted-foreground">{formatDate(trade.started_at)}</TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {data?.total > 20 && (
        <div className="flex justify-center mt-4 space-x-2">
          <Button variant="outline" size="sm" onClick={() => setPage(Math.max(1, page - 1))} disabled={page === 1}>Previous</Button>
          <span className="px-3 py-2 text-sm">Page {page}</span>
          <Button variant="outline" size="sm" onClick={() => setPage(page + 1)} disabled={data?.trades?.length < 20}>Next</Button>
        </div>
      )}
    </div>
  );
}
