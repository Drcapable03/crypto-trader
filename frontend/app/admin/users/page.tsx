"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Table, TableHeader, TableRow, TableHead, TableCell, TableBody } from "@/components/ui/table";
import { Search, Plus, Wallet } from "lucide-react";

export default function AdminUsersPage() {
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [fundUser, setFundUser] = useState<any>(null);
  const [fundAmount, setFundAmount] = useState("");

  const { data, isLoading, refetch } = useQuery({
    queryKey: ["admin-users", search, page],
    queryFn: async () => {
      const params = new URLSearchParams();
      if (search) params.append("search", search);
      params.append("page", String(page));
      const { data } = await api.get(`/v1/admin/users?${params}`);
      return data;
    },
  });

  const handleFund = async () => {
    if (!fundUser || !fundAmount) return;
    try {
      await api.post("/v1/wallet/fund", {
        user_id: fundUser.id,
        amount: Number(fundAmount),
        currency: "USDT",
        description: "Admin funding",
      });
      setFundUser(null);
      setFundAmount("");
      refetch();
      alert("Funds added!");
    } catch (err: any) {
      alert(err.response?.data?.detail || "Failed");
    }
  };

  const handleToggleActive = async (userId: string, isActive: boolean) => {
    try {
      await api.patch(`/v1/admin/users/${userId}`, { is_active: !isActive });
      refetch();
    } catch (err: any) {
      alert(err.response?.data?.detail || "Failed");
    }
  };

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold">Users</h1>
        <div className="flex space-x-2">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <Input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search users..."
              className="pl-9 w-64"
            />
          </div>
        </div>
      </div>

      <Card className="bg-card">
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>User</TableHead>
                <TableHead>Role</TableHead>
                <TableHead>Balance</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Created</TableHead>
                <TableHead>Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isLoading ? (
                <TableRow><TableCell colSpan={6} className="text-center py-8">Loading...</TableCell></TableRow>
              ) : data?.users?.length === 0 ? (
                <TableRow><TableCell colSpan={6} className="text-center py-8">No users found</TableCell></TableRow>
              ) : (
                data?.users?.map((user: any) => (
                  <TableRow key={user.id}>
                    <TableCell>
                      <div>
                        <p className="font-medium">{user.full_name}</p>
                        <p className="text-xs text-muted-foreground">{user.email}</p>
                      </div>
                    </TableCell>
                    <TableCell>
                      <Badge variant={user.role === "admin" ? "default" : "outline"} className="text-xs">
                        {user.role}
                      </Badge>
                    </TableCell>
                    <TableCell>${user.usdt_balance?.toFixed(2)}</TableCell>
                    <TableCell>
                      <Badge variant={user.is_active ? "success" : "danger"} className="text-xs">
                        {user.is_active ? "Active" : "Suspended"}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-xs text-muted-foreground">
                      {new Date(user.created_at).toLocaleDateString()}
                    </TableCell>
                    <TableCell>
                      <div className="flex space-x-1">
                        <Button size="sm" variant="ghost" onClick={() => setFundUser(user)}>
                          <Wallet className="h-4 w-4" />
                        </Button>
                        <Button size="sm" variant="ghost" onClick={() => handleToggleActive(user.id, user.is_active)}>
                          {user.is_active ? "Suspend" : "Activate"}
                        </Button>
                      </div>
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {/* Fund Dialog */}
      {fundUser && (
        <div className="fixed inset-0 z-50 flex items-center justify-center">
          <div className="fixed inset-0 bg-black/50" onClick={() => setFundUser(null)} />
          <div className="relative z-50 bg-background rounded-lg shadow-lg p-6 w-96">
            <h3 className="text-lg font-bold mb-4">Fund Account</h3>
            <p className="text-sm text-muted-foreground mb-4">Add USDT to {fundUser.email}</p>
            <Input
              type="number"
              value={fundAmount}
              onChange={(e) => setFundAmount(e.target.value)}
              placeholder="Amount in USDT"
              className="mb-4"
            />
            <div className="flex space-x-2">
              <Button onClick={handleFund} className="flex-1">Fund</Button>
              <Button variant="outline" onClick={() => setFundUser(null)}>Cancel</Button>
            </div>
          </div>
        </div>
      )}

      {/* Pagination */}
      {data?.total > 20 && (
        <div className="flex justify-center mt-4 space-x-2">
          <Button variant="outline" size="sm" onClick={() => setPage(Math.max(1, page - 1))} disabled={page === 1}>
            Previous
          </Button>
          <span className="px-3 py-2 text-sm">Page {page}</span>
          <Button variant="outline" size="sm" onClick={() => setPage(page + 1)} disabled={data?.users?.length < 20}>
            Next
          </Button>
        </div>
      )}
    </div>
  );
}
