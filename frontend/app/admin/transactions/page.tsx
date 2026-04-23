"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Table, TableHeader, TableRow, TableHead, TableCell, TableBody } from "@/components/ui/table";
import { formatDate, formatCurrency } from "@/lib/utils";

export default function AdminTransactionsPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["admin-transactions"],
    queryFn: async () => {
      const { data } = await api.get("/v1/admin/transactions");
      return data;
    },
  });

  const typeColors: Record<string, string> = {
    deposit: "success",
    withdrawal: "danger",
    trade_win: "success",
    trade_loss: "danger",
    trade_stake: "warning",
    admin_adjustment: "default",
  };

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Transactions</h1>
      <Card className="bg-card">
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Type</TableHead>
                <TableHead>Amount</TableHead>
                <TableHead>Currency</TableHead>
                <TableHead>Balance After</TableHead>
                <TableHead>Description</TableHead>
                <TableHead>Date</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isLoading ? (
                <TableRow><TableCell colSpan={6} className="text-center py-8">Loading...</TableCell></TableRow>
              ) : data?.transactions?.length === 0 ? (
                <TableRow><TableCell colSpan={6} className="text-center py-8">No transactions</TableCell></TableRow>
              ) : (
                data?.transactions?.map((tx: any) => (
                  <TableRow key={tx.id}>
                    <TableCell>
                      <Badge variant={(typeColors[tx.type] as any) || "outline"} className="text-xs capitalize">{tx.type}</Badge>
                    </TableCell>
                    <TableCell className={`font-medium ${tx.amount > 0 ? "text-green-400" : "text-red-400"}`}>
                      {tx.amount > 0 ? "+" : ""}{formatCurrency(tx.amount)}
                    </TableCell>
                    <TableCell className="text-xs">{tx.currency}</TableCell>
                    <TableCell className="text-xs text-muted-foreground">${formatCurrency(tx.balance_after)}</TableCell>
                    <TableCell className="text-xs text-muted-foreground max-w-[200px] truncate">{tx.description || "—"}</TableCell>
                    <TableCell className="text-xs text-muted-foreground">{formatDate(tx.created_at)}</TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  );
}
