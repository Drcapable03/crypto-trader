"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableHeader, TableRow, TableHead, TableCell, TableBody } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { formatDate } from "@/lib/utils";

export default function AdminAuditLogsPage() {
  const [page, setPage] = useState(1);

  const { data, isLoading } = useQuery({
    queryKey: ["admin-audit", page],
    queryFn: async () => {
      const { data } = await api.get(`/v1/admin/audit-logs?page=${page}`);
      return data;
    },
  });

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Audit Logs</h1>
      <Card className="bg-card">
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Action</TableHead>
                <TableHead>Entity</TableHead>
                <TableHead>Details</TableHead>
                <TableHead>Date</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isLoading ? (
                <TableRow><TableCell colSpan={4} className="text-center py-8">Loading...</TableCell></TableRow>
              ) : data?.logs?.length === 0 ? (
                <TableRow><TableCell colSpan={4} className="text-center py-8">No audit logs</TableCell></TableRow>
              ) : (
                data?.logs?.map((log: any) => (
                  <TableRow key={log.id}>
                    <TableCell>
                      <Badge variant="outline" className="text-xs capitalize">{log.action}</Badge>
                    </TableCell>
                    <TableCell className="text-xs text-muted-foreground">
                      {log.entity_type} {log.entity_id ? `(${log.entity_id.slice(0, 8)}...)` : ""}
                    </TableCell>
                    <TableCell className="text-xs text-muted-foreground max-w-[300px] truncate">
                      {log.details_after || log.details_before || "—"}
                    </TableCell>
                    <TableCell className="text-xs text-muted-foreground">{formatDate(log.created_at)}</TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {data?.total > 50 && (
        <div className="flex justify-center mt-4 space-x-2">
          <Button variant="outline" size="sm" onClick={() => setPage(Math.max(1, page - 1))} disabled={page === 1}>Previous</Button>
          <span className="px-3 py-2 text-sm">Page {page}</span>
          <Button variant="outline" size="sm" onClick={() => setPage(page + 1)} disabled={data?.logs?.length < 50}>Next</Button>
        </div>
      )}
    </div>
  );
}
