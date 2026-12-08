import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import {
  AlertTriangle,
  ArrowUpRight,
  BookOpen,
  CheckCircle2,
  Compass,
  FileCheck2,
  FolderKanban,
  Landmark,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { apiFetch } from "@/lib/api";
import { formatDate, formatINR } from "@/lib/utils";
import type { DashboardAnalytics } from "@/types/api";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/common/StatusBadge";

const CHART_COLORS = ["#0F2942", "#0D7377", "#2563EB", "#D97706", "#059669", "#64748B"];

export function DashboardPage() {
  const { data, isLoading, error } = useQuery({
    queryKey: ["dashboard-analytics"],
    queryFn: () => apiFetch<DashboardAnalytics>("/api/dashboard/analytics"),
  });

  if (isLoading) {
    return <div className="py-12 text-center text-sm text-slate-500">Loading live dashboard analytics...</div>;
  }

  if (error || !data) {
    return (
      <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
        Failed to load dashboard analytics: {error instanceof Error ? error.message : "Unknown error"}
      </div>
    );
  }

  const kpis = [
    { label: "Total Schemes in Catalogue", value: data.total_schemes, icon: BookOpen, sub: `${data.central_schemes} Central • ${data.state_schemes} Tamil Nadu` },
    { label: "Verification Required", value: data.verification_required_schemes, icon: AlertTriangle, sub: "Pending circular / G.O. review" },
    { label: "Projects Analysed", value: data.projects_analysed, icon: FolderKanban, sub: `${data.recommended_funding_opportunities} funding matches` },
    { label: "Compliance Assessments", value: data.compliance_assessments, icon: FileCheck2, sub: `${data.pending_approvals} roadmap tasks pending` },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-[#0F2942]">Government Intelligence Dashboard</h1>
          <p className="text-sm text-slate-600">{data.data_label}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link to="/schemes">
            <Button variant="outline">Browse Scheme Universe</Button>
          </Link>
          <Link to="/planner">
            <Button variant="teal">
              <Compass className="h-4 w-4" /> Plan New Project
            </Button>
          </Link>
        </div>
      </div>

      {/* KPI Grid */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {kpis.map((k) => {
          const Icon = k.icon;
          return (
            <Card key={k.label}>
              <CardContent className="p-5">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-medium text-slate-500">{k.label}</span>
                  <Icon className="h-4 w-4 text-[#0D7377]" />
                </div>
                <div className="mt-2 text-2xl font-bold text-[#0F2942]">{k.value}</div>
                <div className="mt-1 text-xs text-slate-500">{k.sub}</div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      {/* Charts Row 1 */}
      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Sector-Wise Scheme Distribution</CardTitle>
            <CardDescription>Verified Central & Tamil Nadu scheme coverage by sector</CardDescription>
          </CardHeader>
          <CardContent className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.sector_distribution} layout="vertical" margin={{ left: 20, right: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis type="number" allowDecimals={false} tick={{ fontSize: 11 }} />
                <YAxis dataKey="sector" type="category" width={150} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="count" fill="#0F2942" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Government-Level & Funding Opportunity Analysis</CardTitle>
            <CardDescription>Central vs State distribution and indicative scheme allocations (INR)</CardDescription>
          </CardHeader>
          <CardContent className="grid h-72 gap-4 sm:grid-cols-2">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data.scheme_distribution_by_level}
                  dataKey="count"
                  nameKey="level"
                  cx="50%"
                  cy="50%"
                  outerRadius={72}
                  label={({ name, value }) => `${String(name).split(" ")[0]}: ${value}`}
                >
                  {data.scheme_distribution_by_level.map((_, idx) => (
                    <Cell key={idx} fill={CHART_COLORS[idx % CHART_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>

            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.funding_opportunity_analysis}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="scheme" tick={{ fontSize: 10 }} />
                <YAxis tick={{ fontSize: 10 }} />
                <Tooltip formatter={(val) => formatINR(Number(val))} />
                <Bar dataKey="allocated_inr" fill="#0D7377" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Projects & Recent Activity */}
      <div className="grid gap-6 lg:grid-cols-12">
        <Card className="lg:col-span-7">
          <CardHeader className="flex flex-row items-center justify-between">
            <div>
              <CardTitle>Recent Project Analyses</CardTitle>
              <CardDescription>Click a project to inspect scheme rankings, convergence & roadmap</CardDescription>
            </div>
            <Link to="/planner">
              <Button size="sm" variant="outline">New Project</Button>
            </Link>
          </CardHeader>
          <CardContent className="space-y-3">
            {data.recent_projects.map((p) => (
              <div
                key={p.id}
                className="flex flex-col justify-between gap-3 rounded-lg border border-slate-200 p-3.5 sm:flex-row sm:items-center"
              >
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-sm font-semibold text-[#0F2942]">{p.title}</span>
                    {p.is_demo && <Badge variant="outline">Demo Seed</Badge>}
                  </div>
                  <div className="mt-1 text-xs text-slate-500">
                    {p.location} • {p.sector} • Budget: {formatINR(p.estimated_budget_inr)}
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <StatusBadge status={p.status} />
                  <Link to={`/planner/${p.id}/results`}>
                    <Button size="sm" variant="teal">
                      View <ArrowUpRight className="h-3.5 w-3.5" />
                    </Button>
                  </Link>
                </div>
              </div>
            ))}
          </CardContent>
        </Card>

        <Card className="lg:col-span-5">
          <CardHeader>
            <CardTitle>Compliance & Audit Activity</CardTitle>
            <CardDescription>Live compliance distribution and recent system actions</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex flex-wrap gap-2">
              {data.compliance_status_distribution.map((c) => (
                <div key={c.status} className="flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-1.5 text-xs">
                  <CheckCircle2 className="h-3.5 w-3.5 text-[#0D7377]" />
                  <span className="font-medium">{c.status}:</span>
                  <span className="font-bold text-[#0F2942]">{c.count}</span>
                </div>
              ))}
            </div>

            <div className="space-y-2">
              {data.recent_activity.slice(0, 6).map((log) => (
                <div key={log.id} className="flex items-start justify-between gap-2 border-b border-slate-100 pb-2 text-xs last:border-0">
                  <div>
                    <span className="font-semibold text-[#0F2942]">{log.action}</span>
                    <div className="text-slate-500">{log.user_email} • {log.resource_type}</div>
                  </div>
                  <span className="shrink-0 text-slate-400">{formatDate(log.created_at)}</span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
