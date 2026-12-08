import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";
import {
  AlertTriangle,
  CheckCircle2,
  ExternalLink,
  FileCheck2,
  GitBranch,
  RefreshCw,
  Scale,
  Wallet,
} from "lucide-react";
import { apiFetch } from "@/lib/api";
import { formatINR } from "@/lib/utils";
import type { ProjectAnalysis } from "@/types/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { StatusBadge } from "@/components/common/StatusBadge";
import { AgentTimeline } from "@/components/common/AgentTimeline";

export function RecommendationResultsPage() {
  const { projectId } = useParams<{ projectId: string }>();
  const queryClient = useQueryClient();

  const { data, isLoading, error } = useQuery({
    queryKey: ["project-analysis", projectId],
    queryFn: () => apiFetch<ProjectAnalysis>(`/api/projects/${projectId}/analysis`),
    enabled: Boolean(projectId),
  });

  const reanalyseMutation = useMutation({
    mutationFn: () =>
      apiFetch<ProjectAnalysis>(`/api/projects/${projectId}/analyse`, {
        method: "POST",
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["project-analysis", projectId] });
    },
  });

  if (isLoading) return <div className="py-12 text-center text-sm text-slate-500">Loading AI recommendations...</div>;
  if (error || !data) {
    return (
      <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
        Error loading analysis: {error instanceof Error ? error.message : "Not found"}
      </div>
    );
  }

  const { project, matches, convergence_recommendations, funding_summary, extracted_parameters } = data;
  const topThreeIds = matches.slice(0, 3).map((m) => m.scheme_id).join(",");

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <Badge variant="teal">{project.sector}</Badge>
            <StatusBadge status={project.status} />
            {project.is_demo && <Badge variant="outline">Synthetic Demo Project</Badge>}
          </div>
          <h1 className="mt-2 text-2xl font-bold text-[#0F2942]">{project.title}</h1>
          <p className="text-sm text-slate-600">
            {project.location} ({project.panchayat_or_ulb}, {project.district}) • Budget:{" "}
            <strong>{formatINR(project.estimated_budget_inr)}</strong> • Timeline: {project.timeline_months} months
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => reanalyseMutation.mutate()}
            disabled={reanalyseMutation.isPending}
          >
            <RefreshCw className={`h-4 w-4 ${reanalyseMutation.isPending ? "animate-spin" : ""}`} />
            Re-run Analysis
          </Button>
          <Link to={`/schemes/compare?ids=${topThreeIds}`}>
            <Button variant="outline" size="sm">
              <Scale className="h-4 w-4" /> Compare Top 3
            </Button>
          </Link>
          <Link to={`/funding/${project.id}`}>
            <Button variant="outline" size="sm">
              <Wallet className="h-4 w-4" /> Funding Split
            </Button>
          </Link>
          <Link to={`/compliance?projectId=${project.id}`}>
            <Button variant="outline" size="sm">
              <FileCheck2 className="h-4 w-4" /> Run Compliance
            </Button>
          </Link>
          <Link to={`/roadmaps/${project.id}`}>
            <Button variant="teal" size="sm">
              <GitBranch className="h-4 w-4" /> DPR Roadmap
            </Button>
          </Link>
        </div>
      </div>

      {/* Agent Activity Timeline */}
      <AgentTimeline stages={project.agent_timeline} mode={project.analysis_mode} />

      {/* Extracted Parameters & Funding Snapshot */}
      <div className="grid gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Structured Parameters Extracted by Project Understanding Agent</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-xs">
            <div><strong>Jurisdiction:</strong> {String(extracted_parameters.jurisdiction_level || project.panchayat_or_ulb)}</div>
            <div><strong>Applicant Entity:</strong> {String(extracted_parameters.applicant_entity || project.panchayat_or_ulb)}</div>
            <div><strong>Target Assets / Buildings:</strong> {Array.isArray(extracted_parameters.building_types) ? extracted_parameters.building_types.join(", ") : "Public Infrastructure"}</div>
            <div><strong>Key Components:</strong> {Array.isArray(extracted_parameters.key_components) ? extracted_parameters.key_components.join(", ") : project.components.join(", ")}</div>
            <div><strong>Scope Summary:</strong> {String(extracted_parameters.extracted_scope || project.objective)}</div>
          </CardContent>
        </Card>

        <Card className="border-teal-200 bg-teal-50/40">
          <CardHeader>
            <CardTitle>Indicative Multi-Scheme Funding Coverage</CardTitle>
            <CardDescription>{funding_summary.advisory}</CardDescription>
          </CardHeader>
          <CardContent className="grid grid-cols-2 gap-3 text-xs sm:grid-cols-4">
            <div className="rounded-lg bg-white p-3 border border-slate-200">
              <div className="text-slate-500">Total Outlay</div>
              <div className="mt-1 text-sm font-bold text-[#0F2942]">{formatINR(funding_summary.estimated_budget_inr)}</div>
            </div>
            <div className="rounded-lg bg-white p-3 border border-slate-200">
              <div className="text-slate-500">Covered by Schemes</div>
              <div className="mt-1 text-sm font-bold text-[#0D7377]">{formatINR(funding_summary.recommended_covered_inr)}</div>
            </div>
            <div className="rounded-lg bg-white p-3 border border-slate-200">
              <div className="text-slate-500">Central Share</div>
              <div className="mt-1 text-sm font-bold text-[#0F2942]">{formatINR(funding_summary.central_contribution_inr)}</div>
            </div>
            <div className="rounded-lg bg-white p-3 border border-slate-200">
              <div className="text-slate-500">Uncovered Gap</div>
              <div className="mt-1 text-sm font-bold text-amber-700">{formatINR(funding_summary.uncovered_gap_inr)}</div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Ranked Scheme Matches */}
      <div className="space-y-4">
        <h2 className="text-lg font-bold text-[#0F2942]">
          Ranked Scheme Recommendations (Explainable 100-Point Scoring)
        </h2>

        {matches.map((m) => (
          <Card key={m.id} className={m.eligibility_status === "Ineligible" ? "border-red-200 bg-red-50/20" : ""}>
            <CardContent className="p-5">
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <Badge variant={m.government_level === "Central" ? "default" : "teal"}>
                      {m.government_level}
                    </Badge>
                    <StatusBadge status={m.eligibility_status} />
                    <Badge variant="outline">Scheme Status: {m.status}</Badge>
                    {m.convergence_group && <Badge variant="secondary">{m.convergence_group}</Badge>}
                  </div>
                  <Link to={`/schemes/${m.scheme_id}`} className="mt-2 block text-lg font-bold text-[#0F2942] hover:underline">
                    {m.scheme_name} ({m.scheme_code})
                  </Link>
                  <p className="text-xs text-slate-500">{m.ministry_or_department}</p>
                </div>

                <div className="flex items-center gap-4">
                  <div className="text-right">
                    <div className="text-[11px] font-medium text-slate-500">Relevance Score</div>
                    <div className="text-2xl font-bold text-[#0F2942]">{m.relevance_score.toFixed(1)}%</div>
                  </div>
                  {m.recommended_share_inr > 0 && (
                    <div className="rounded-lg border border-teal-200 bg-teal-50 px-3 py-1.5 text-right">
                      <div className="text-[11px] text-[#0D7377]">Indicative Share</div>
                      <div className="text-sm font-bold text-[#0F2942]">{formatINR(m.recommended_share_inr)}</div>
                    </div>
                  )}
                </div>
              </div>

              {/* Explainable Score Breakdown */}
              <div className="mt-4 grid grid-cols-2 gap-2 rounded-lg bg-slate-50 p-3 text-xs sm:grid-cols-4">
                <div>
                  <span className="text-slate-500">Sector Alignment (30):</span>{" "}
                  <strong>{String(m.score_breakdown.sector_alignment_30 ?? "-")}</strong>
                </div>
                <div>
                  <span className="text-slate-500">Applicant / Scope (30):</span>{" "}
                  <strong>{String(m.score_breakdown.applicant_jurisdiction_30 ?? "-")}</strong>
                </div>
                <div>
                  <span className="text-slate-500">Components (25):</span>{" "}
                  <strong>{String(m.score_breakdown.component_coverage_25 ?? "-")}</strong>
                </div>
                <div>
                  <span className="text-slate-500">Financial / Status (15):</span>{" "}
                  <strong>{String(m.score_breakdown.financial_status_readiness_15 ?? "-")}</strong>
                </div>
              </div>

              <div className="mt-4 grid gap-4 text-xs md:grid-cols-3">
                <div>
                  <div className="mb-1 flex items-center gap-1 font-semibold text-emerald-800">
                    <CheckCircle2 className="h-3.5 w-3.5" /> Matching Reasons
                  </div>
                  <ul className="list-inside list-disc space-y-1 text-slate-700">
                    {m.matching_reasons.map((r, i) => <li key={i}>{r}</li>)}
                  </ul>
                </div>

                <div>
                  <div className="mb-1 flex items-center gap-1 font-semibold text-red-700">
                    <AlertTriangle className="h-3.5 w-3.5" /> Important Restrictions
                  </div>
                  <ul className="list-inside list-disc space-y-1 text-slate-700">
                    {m.important_restrictions.map((r, i) => <li key={i}>{r}</li>)}
                  </ul>
                </div>

                <div>
                  <div className="mb-1 font-semibold text-amber-800">Unverified Conditions (Officer Review)</div>
                  <ul className="list-inside list-disc space-y-1 text-slate-700">
                    {m.unverified_conditions.map((u, i) => <li key={i}>{u}</li>)}
                  </ul>
                </div>
              </div>

              <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-3 text-xs">
                <div className="text-slate-500">
                  Required Docs: {m.required_documents.map((d) => d.title).join(" • ") || "Check portal"}
                </div>
                <div className="flex items-center gap-3">
                  <a
                    href={m.official_source_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 text-[#0D7377] hover:underline"
                  >
                    Official Guideline <ExternalLink className="h-3 w-3" />
                  </a>
                  <Link to={`/compliance?projectId=${project.id}&schemeId=${m.scheme_id}`} className="font-semibold text-[#0F2942] hover:underline">
                    Audit Compliance →
                  </Link>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Convergence Matrix */}
      {convergence_recommendations.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Documented Scheme Convergence & Guardrail Validation</CardTitle>
            <CardDescription>Only convergence pairs supported by official guidelines are recommended.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {convergence_recommendations.map((c, idx) => (
              <div key={idx} className="rounded-lg border border-slate-200 p-4 text-xs">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="font-bold text-[#0F2942]">
                    {c.scheme_a} + {c.scheme_b}
                  </span>
                  <StatusBadge status={c.compatibility} />
                </div>
                <p className="mt-1.5 text-slate-700">{c.rationale}</p>
                <p className="mt-1 font-medium text-[#0D7377]">Anti-Duplication Guardrail: {c.anti_duplication_guardrail}</p>
              </div>
            ))}
          </CardContent>
        </Card>
      )}
    </div>
  );
}
