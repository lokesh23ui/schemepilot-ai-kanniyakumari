import { useQuery } from "@tanstack/react-query";
import { Settings, ShieldCheck } from "lucide-react";
import { apiFetch, getApiBaseUrl } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";

interface HealthStatus {
  status: string;
  service: string;
  version: string;
  environment: string;
  demo_mode: boolean;
  ai_mode: string;
  database_dialect: string;
}

export function SettingsPage() {
  const { user, demoLogin } = useAuth();

  const { data: health } = useQuery({
    queryKey: ["backend-health"],
    queryFn: () => apiFetch<HealthStatus>("/health"),
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="flex items-center gap-2 text-2xl font-bold text-[#0F2942]">
          <Settings className="h-6 w-6 text-[#0D7377]" /> User Profile & System Settings
        </h1>
        <p className="text-sm text-slate-600">
          Inspect your active role permissions, switch demo evaluation roles, and verify backend/AI connectivity.
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Active Officer / User Profile</CardTitle>
            <CardDescription>Role-based authorization context</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3 text-xs">
            {user && (
              <>
                <div className="flex items-center justify-between rounded-lg bg-slate-50 p-3">
                  <div>
                    <div className="text-sm font-bold text-[#0F2942]">{user.full_name}</div>
                    <div className="text-slate-500">{user.email}</div>
                  </div>
                  <Badge variant="teal" className="uppercase">{user.role?.name}</Badge>
                </div>
                <div><strong>Designation:</strong> {user.designation}</div>
                <div><strong>Department:</strong> {user.department}</div>
                <div><strong>District:</strong> {user.district}</div>
                <div>
                  <strong>Permissions:</strong>{" "}
                  <div className="mt-1.5 flex flex-wrap gap-1.5">
                    {user.role?.permissions.map((p) => (
                      <Badge key={p} variant="outline">{p}</Badge>
                    ))}
                  </div>
                </div>
                <div className="border-t border-slate-100 pt-3">
                  <div className="mb-2 font-semibold text-slate-700">Quick Switch Demo Persona:</div>
                  <div className="flex flex-wrap gap-2">
                    <Button size="sm" variant="outline" onClick={() => demoLogin("officer")}>Officer</Button>
                    <Button size="sm" variant="teal" onClick={() => demoLogin("admin")}>Administrator</Button>
                    <Button size="sm" variant="outline" onClick={() => demoLogin("evaluator")}>Evaluator</Button>
                  </div>
                </div>
              </>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <ShieldCheck className="h-5 w-5 text-[#0D7377]" /> Backend & AI Runtime Status
            </CardTitle>
            <CardDescription>Connected API endpoint: {getApiBaseUrl()}</CardDescription>
          </CardHeader>
          <CardContent className="space-y-2.5 text-xs">
            {health ? (
              <>
                <div className="flex items-center justify-between border-b border-slate-100 pb-2">
                  <span className="text-slate-500">API Status</span>
                  <Badge variant="success">{health.status.toUpperCase()}</Badge>
                </div>
                <div className="flex items-center justify-between border-b border-slate-100 pb-2">
                  <span className="text-slate-500">AI Orchestration Mode</span>
                  <Badge variant="teal">{health.ai_mode}</Badge>
                </div>
                <div className="flex items-center justify-between border-b border-slate-100 pb-2">
                  <span className="text-slate-500">Database Dialect</span>
                  <span className="font-semibold text-[#0F2942]">{health.database_dialect}</span>
                </div>
                <div className="flex items-center justify-between border-b border-slate-100 pb-2">
                  <span className="text-slate-500">Environment</span>
                  <span className="font-semibold text-[#0F2942]">{health.environment}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-slate-500">Demo Mode</span>
                  <span className="font-semibold text-[#0F2942]">{health.demo_mode ? "Enabled" : "Disabled"}</span>
                </div>
              </>
            ) : (
              <div className="text-slate-500">Checking backend connectivity...</div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
