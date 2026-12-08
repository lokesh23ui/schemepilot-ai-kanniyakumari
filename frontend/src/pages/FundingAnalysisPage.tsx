import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";
import { AlertTriangle, CheckCircle2, Wallet } from "lucide-react";
import { Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { apiFetch } from "@/lib/api";
import { formatINR } from "@/lib/utils";
import type { ConvergenceRecommendation, FundingSummary, Project } from "@/types/api";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Select } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/common/StatusBadge";

interface FundingResponse {
  project: Project;
  funding_summary: FundingSummary;
  funding_breakdown: {
    scheme_id: string;
    scheme_name: string;
    scheme_code: string;
    government_level: string;
    assistance_type: string;
    funding_pattern: string;
    central_share_pct: number;
    state_share_pct: number;
    beneficiary_share_pct: number;
    financial_ceiling_inr?: number | null;
    recommended_share_inr: number;
    eligible_components: string[];
    prohibited_components: string[];
    convergence_group?: string | null;
    eligibility_status: string;
  }[];
  convergence_recommendations: ConvergenceRecommendation[];
}

const COLORS = ["#0F2942", "#0D7377", "#64748B", "#D97706"];

export function FundingAnalysisPage() {
  const { projectId: routeProjectId } = useParams<{ projectId?: string }>();
  const [selectedId, setSelectedId] = useState<string>(routeProjectId || "");

  const { data: projects = [] } = useQuery({
    queryKey: ["projects"],
    queryFn: () => apiFetch<Project[]>("/api/projects"),
  });

  const activeProjectId = selectedId || routeProjectId || projects[0]?.id;

  const { data, isLoading } = useQuery({
    queryKey: ["project-funding", activeProjectId],
    queryFn: () => apiFetch<FundingResponse>(`/api/projects/${activeProjectId}/funding`),
    enabled: Boolean(activeProjectId),
  });

  const shareChartData = data
    ? [
        { name: "Central Govt", value: data.funding_summary.central_contribution_inr },
        { name: "State Govt", value: data.funding_summary.state_contribution_inr },
        { name: "Local / Public", value: data.funding_summary.community_or_local_body_share_inr },
        { name: "Uncovered Gap", value: data.funding_summary.uncovered_gap_inr },
      ].filter((d) => d.value > 0)
    : [];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold text-[#0F2942]">
            <Wallet className="h-6 w-6 text-[#0D7377]" /> Funding & Convergence Intelligence
          </h1>
          <p className="text-sm text-slate-600">
            Consolidated funding ceilings, Centre-State-Community cost sharing, and anti-duplication convergence rules.
          </p>
        </div>

        <div className="w-full sm:w-80">
          <Select value={activeProjectId || ""} onChange={(e) => setSelectedId(e.target.value)}>
            {projects.map((p) => (
              <option key={p.id} value={p.id}>{p.title}</option>
            ))}
          </Select>
        </div>
      </div>

      {isLoading || !data ? (
        <div className="py-12 text-center text-sm text-slate-500">Loading funding analysis...</div>
      ) : (
        <>
          {/* Summary KPIs */}
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Card>
              <CardContent className="p-4">
                <div className="text-xs text-slate-500">Estimated Project Budget</div>
                <div className="mt-1 text-xl font-bold text-[#0F2942]">{formatINR(data.funding_summary.estimated_budget_inr)}</div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-4">
                <div className="text-xs text-slate-500">Central Share (Converged)</div>
                <div className="mt-1 text-xl font-bold text-[#0F2942]">{formatINR(data.funding_summary.central_contribution_inr)}</div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-4">
                <div className="text-xs text-slate-500">Tamil Nadu State Share</div>
                <div className="mt-1 text-xl font-bold text-[#0D7377]">{formatINR(data.funding_summary.state_contribution_inr)}</div>
              </CardContent>
            </Card>
            <Card>
              <CardContent className="p-4">
                <div className="text-xs text-slate-500">Local / Community + Gap</div>
                <div className="mt-1 text-xl font-bold text-amber-700">
                  {formatINR(data.funding_summary.community_or_local_body_share_inr + data.funding_summary.uncovered_gap_inr)}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Visual Charts */}
          <div className="grid gap-6 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle>Funding Source Share Breakdown</CardTitle>
                <CardDescription>Distribution across Central, State, Public Contribution & Gap</CardDescription>
              </CardHeader>
              <CardContent className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={shareChartData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={78} label>
                      {shareChartData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                    </Pie>
                    <Tooltip formatter={(val) => formatINR(Number(val))} />
                  </PieChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Scheme-Wise Recommended Allocation</CardTitle>
                <CardDescription>Indicative INR allocation respecting individual scheme ceilings</CardDescription>
              </CardHeader>
              <CardContent className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.funding_breakdown.filter((b) => b.recommended_share_inr > 0)}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                    <XAxis dataKey="scheme_code" tick={{ fontSize: 11 }} />
                    <YAxis tick={{ fontSize: 11 }} />
                    <Tooltip formatter={(val) => formatINR(Number(val))} />
                    <Bar dataKey="recommended_share_inr" fill="#0D7377" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </div>

          {/* Consolidated Funding Table */}
          <Card>
            <CardHeader>
              <CardTitle>Consolidated Funding Comparison Table</CardTitle>
              <CardDescription>{data.funding_summary.advisory}</CardDescription>
            </CardHeader>
            <CardContent className="overflow-x-auto">
              <table className="w-full min-w-[700px] border-collapse text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 bg-slate-50 text-slate-600">
                    <th className="p-3">Scheme</th>
                    <th className="p-3">Assistance Type</th>
                    <th className="p-3">Sharing Pattern</th>
                    <th className="p-3">Ceiling</th>
                    <th className="p-3">Recommended</th>
                    <th className="p-3">Eligibility</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {data.funding_breakdown.map((b) => (
                    <tr key={b.scheme_id}>
                      <td className="p-3">
                        <Link to={`/schemes/${b.scheme_id}`} className="font-semibold text-[#0F2942] hover:underline">
                          {b.scheme_name}
                        </Link>
                        <div className="text-[11px] text-slate-500">{b.government_level} • {b.scheme_code}</div>
                      </td>
                      <td className="p-3">{b.assistance_type}</td>
                      <td className="p-3">{b.funding_pattern}</td>
                      <td className="p-3">{formatINR(b.financial_ceiling_inr)}</td>
                      <td className="p-3 font-bold text-[#0D7377]">{formatINR(b.recommended_share_inr)}</td>
                      <td className="p-3"><StatusBadge status={b.eligibility_status} /></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardContent>
          </Card>

          {/* Convergence & Overlapping Funding Warnings */}
          <Card>
            <CardHeader>
              <CardTitle>Convergence Compatibility & Duplicate-Funding Safeguards</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {data.convergence_recommendations.map((c, idx) => (
                <div key={idx} className="rounded-lg border border-slate-200 p-4 text-xs">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2 font-bold text-[#0F2942]">
                      {c.compatibility.includes("Prohibited") ? (
                        <AlertTriangle className="h-4 w-4 text-red-600" />
                      ) : (
                        <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                      )}
                      <span>{c.scheme_a} ↔ {c.scheme_b}</span>
                    </div>
                    <StatusBadge status={c.compatibility} />
                  </div>
                  <p className="mt-1.5 text-slate-700">{c.rationale}</p>
                  <p className="mt-1 font-medium text-[#0D7377]">Restriction / Guardrail: {c.anti_duplication_guardrail}</p>
                </div>
              ))}
              <div className="flex justify-end pt-2">
                <Link to={`/roadmaps/${data.project.id}`}>
                  <Button variant="teal">Proceed to Implementation Roadmap →</Button>
                </Link>
              </div>
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
}
