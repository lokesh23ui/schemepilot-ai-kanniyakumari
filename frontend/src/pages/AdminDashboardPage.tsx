import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { ShieldAlert, ShieldCheck, UserCheck, Users } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { formatDate } from "@/lib/utils";
import { useAuth } from "@/context/AuthContext";
import type { AuditLog, SchemeSummary, User } from "@/types/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Select } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { StatusBadge } from "@/components/common/StatusBadge";

export function AdminDashboardPage() {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const isAdmin = user?.role?.name === "admin";

  const { data: users = [] } = useQuery({
    queryKey: ["admin-users"],
    queryFn: () => apiFetch<User[]>("/api/admin/users"),
    enabled: isAdmin,
  });

  const { data: outdated = [] } = useQuery({
    queryKey: ["admin-outdated"],
    queryFn: () => apiFetch<SchemeSummary[]>("/api/admin/outdated-schemes"),
    enabled: isAdmin,
  });

  const { data: logs = [] } = useQuery({
    queryKey: ["admin-logs"],
    queryFn: () => apiFetch<AuditLog[]>("/api/admin/audit-logs?limit=25"),
    enabled: isAdmin,
  });

  const roleMutation = useMutation({
    mutationFn: ({ userId, roleName }: { userId: string; roleName: string }) =>
      apiFetch(`/api/admin/users/${userId}`, {
        method: "PATCH",
        body: JSON.stringify({ role_name: roleName }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin-users"] });
      queryClient.invalidateQueries({ queryKey: ["admin-logs"] });
    },
  });

  if (!isAdmin) {
    return (
      <Card className="border-amber-300 bg-amber-50">
        <CardContent className="flex items-center gap-3 p-6 text-sm text-amber-950">
          <ShieldAlert className="h-5 w-5 shrink-0 text-amber-700" />
          <div>
            <strong>Administrator Role Required:</strong> You are currently signed in as <strong>{user?.role?.name}</strong>. Use the Demo Login for Administrator on the login screen to manage schemes, user roles, and audit logs.
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold text-[#0F2942]">
            <ShieldCheck className="h-6 w-6 text-[#0D7377]" /> Administration & Governance Console
          </h1>
          <p className="text-sm text-slate-600">
            Manage scheme verifications, user role permissions, and compliance audit trails.
          </p>
        </div>
        <Link to="/admin/verifications">
          <Button variant="teal">
            <UserCheck className="h-4 w-4" /> Manage Scheme Verifications ({outdated.length})
          </Button>
        </Link>
      </div>

      {/* Outdated / Unverified Queue */}
      <Card>
        <CardHeader>
          <CardTitle>Schemes Requiring Verification or Revision</CardTitle>
          <CardDescription>Records flagged Verification Required, Under Revision, or Closed</CardDescription>
        </CardHeader>
        <CardContent className="space-y-2.5">
          {outdated.length === 0 ? (
            <div className="text-xs text-slate-500">All scheme records are currently verified Active.</div>
          ) : (
            outdated.map((s) => (
              <div key={s.id} className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-slate-200 p-3 text-xs">
                <div>
                  <span className="font-bold text-[#0F2942]">{s.name}</span>
                  <div className="text-slate-500">{s.ministry_or_department} • Last verified: {formatDate(s.last_verified_at)}</div>
                </div>
                <div className="flex items-center gap-2">
                  <StatusBadge status={s.status} />
                  <Link to="/admin/verifications">
                    <Button size="sm" variant="outline">Review</Button>
                  </Link>
                </div>
              </div>
            ))
          )}
        </CardContent>
      </Card>

      {/* User & Role Management */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Users className="h-4 w-4 text-[#0D7377]" /> User Accounts & Role-Based Permissions
          </CardTitle>
        </CardHeader>
        <CardContent className="overflow-x-auto">
          <table className="w-full min-w-[600px] border-collapse text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 text-slate-600">
                <th className="p-3">Officer Name</th>
                <th className="p-3">Email</th>
                <th className="p-3">Department</th>
                <th className="p-3">Role</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {users.map((u) => (
                <tr key={u.id}>
                  <td className="p-3 font-medium text-[#0F2942]">{u.full_name}</td>
                  <td className="p-3 text-slate-600">{u.email}</td>
                  <td className="p-3 text-slate-600">{u.department}</td>
                  <td className="p-3 w-40">
                    <Select
                      value={u.role?.name}
                      onChange={(e) => roleMutation.mutate({ userId: u.id, roleName: e.target.value })}
                    >
                      <option value="admin">admin</option>
                      <option value="officer">officer</option>
                      <option value="evaluator">evaluator</option>
                    </Select>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </CardContent>
      </Card>

      {/* Audit Logs */}
      <Card>
        <CardHeader>
          <CardTitle>System Audit Logs</CardTitle>
          <CardDescription>Immutable log of logins, scheme updates, compliance evaluations, and PDF exports</CardDescription>
        </CardHeader>
        <CardContent className="space-y-2 text-xs">
          {logs.map((log) => (
            <div key={log.id} className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-2 last:border-0">
              <div>
                <Badge variant="outline" className="mr-2">{log.action}</Badge>
                <span className="font-medium text-slate-800">{log.user_email}</span>
                <span className="ml-2 text-slate-500">({log.resource_type})</span>
              </div>
              <span className="text-slate-400">{formatDate(log.created_at)}</span>
            </div>
          ))}
        </CardContent>
      </Card>
    </div>
  );
}
