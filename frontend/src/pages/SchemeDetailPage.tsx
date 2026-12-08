import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";
import {
  ArrowLeft,
  Bookmark,
  CheckCircle2,
  ExternalLink,
  FileText,
  History,
  ShieldAlert,
} from "lucide-react";
import { apiFetch } from "@/lib/api";
import { formatDate, formatINR } from "@/lib/utils";
import type { SchemeDetail } from "@/types/api";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { StatusBadge } from "@/components/common/StatusBadge";

export function SchemeDetailPage() {
  const { id } = useParams<{ id: string }>();
  const queryClient = useQueryClient();

  const { data: scheme, isLoading, error } = useQuery({
    queryKey: ["scheme", id],
    queryFn: () => apiFetch<SchemeDetail>(`/api/schemes/${id}`),
    enabled: Boolean(id),
  });

  const bookmarkMutation = useMutation({
    mutationFn: (currentlyBookmarked: boolean) =>
      apiFetch(`/api/schemes/${id}/bookmark`, {
        method: currentlyBookmarked ? "DELETE" : "POST",
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["scheme", id] });
      queryClient.invalidateQueries({ queryKey: ["schemes"] });
    },
  });

  if (isLoading) return <div className="py-12 text-center text-sm text-slate-500">Loading scheme details...</div>;
  if (error || !scheme) {
    return (
      <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
        Unable to load scheme details: {error instanceof Error ? error.message : "Not found"}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Link to="/schemes" className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-[#0F2942]">
          <ArrowLeft className="h-4 w-4" /> Back to Scheme Universe
        </Link>
        <div className="flex flex-wrap items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => bookmarkMutation.mutate(scheme.is_bookmarked)}
          >
            <Bookmark className={`h-4 w-4 ${scheme.is_bookmarked ? "fill-[#0D7377] text-[#0D7377]" : ""}`} />
            {scheme.is_bookmarked ? "Bookmarked" : "Bookmark"}
          </Button>
          <a href={scheme.application_url} target="_blank" rel="noreferrer">
            <Button variant="teal" size="sm">
              Official Portal <ExternalLink className="h-3.5 w-3.5" />
            </Button>
          </a>
        </div>
      </div>

      {/* Header Summary */}
      <Card>
        <CardContent className="p-6">
          <div className="flex flex-wrap items-center gap-2">
            <Badge variant={scheme.government_level === "Central" ? "default" : "teal"}>
              {scheme.government_level} Government
            </Badge>
            <StatusBadge status={scheme.status} />
            <Badge variant="outline">Ref: {scheme.code}</Badge>
            <Badge variant="secondary">{scheme.sector}</Badge>
            <Badge variant="secondary">{scheme.category}</Badge>
          </div>

          <h1 className="mt-3 text-2xl font-bold text-[#0F2942]">{scheme.name}</h1>
          <p className="mt-1 text-sm font-medium text-[#0D7377]">{scheme.ministry_or_department}</p>

          <div className="mt-4 grid gap-4 border-t border-slate-100 pt-4 text-sm md:grid-cols-2">
            <div>
              <span className="text-xs font-semibold uppercase text-slate-400">Objective</span>
              <p className="mt-1 text-slate-700">{scheme.objective}</p>
            </div>
            <div>
              <span className="text-xs font-semibold uppercase text-slate-400">Description & Scope</span>
              <p className="mt-1 text-slate-700">{scheme.description}</p>
            </div>
          </div>

          <div className="mt-4 grid gap-4 rounded-lg bg-slate-50 p-4 text-xs md:grid-cols-3">
            <div>
              <span className="font-semibold text-slate-500">Intended Beneficiaries</span>
              <p className="mt-1 text-slate-800">{scheme.beneficiaries}</p>
            </div>
            <div>
              <span className="font-semibold text-slate-500">Last Verified Date</span>
              <p className="mt-1 text-slate-800">{formatDate(scheme.last_verified_at)}</p>
            </div>
            <div>
              <span className="font-semibold text-slate-500">Official Source URL</span>
              <p className="mt-1">
                <a
                  href={scheme.official_source_url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 font-medium text-[#0D7377] hover:underline"
                >
                  {scheme.official_source_url} <ExternalLink className="h-3 w-3" />
                </a>
              </p>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Eligibility Rules & Funding Details */}
      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Detailed Eligibility Requirements</CardTitle>
            <CardDescription>Applicable income, location, applicant type, and technical conditions</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {scheme.eligibility_rules.map((r) => (
              <div key={r.id} className="rounded-lg border border-slate-200 p-3.5 text-xs">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold text-[#0F2942]">{r.rule_title}</span>
                  <Badge variant={r.is_mandatory ? "default" : "outline"}>
                    {r.is_mandatory ? "Mandatory" : "Conditional"}
                  </Badge>
                </div>
                <p className="mt-1.5 text-slate-700">{r.condition_text}</p>
                <div className="mt-2 flex flex-wrap gap-3 text-[11px] text-slate-500">
                  <span>Applicant: {r.applicant_type}</span>
                  <span>Scope: {r.location_scope}</span>
                  {r.income_limit && <span>Income: {r.income_limit}</span>}
                  {r.age_limit && <span>Age: {r.age_limit}</span>}
                </div>
                <div className="mt-1 text-[11px] font-medium text-[#0D7377]">Source: {r.source_reference}</div>
              </div>
            ))}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Benefits, Funding Pattern & Financial Ceilings</CardTitle>
            <CardDescription>Central, State, and Beneficiary share ratios with eligible/prohibited items</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {scheme.funding_details.map((f) => (
              <div key={f.id} className="space-y-3 rounded-lg border border-slate-200 p-4 text-xs">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-semibold text-[#0F2942]">{f.assistance_type}</span>
                  <Badge variant="teal">Ceiling: {formatINR(f.financial_ceiling_inr)}</Badge>
                </div>
                <p className="font-medium text-slate-800">{f.funding_pattern}</p>
                <p className="text-slate-600">{f.ceiling_description}</p>

                <div className="grid grid-cols-3 gap-2 rounded-lg bg-slate-50 p-2.5 text-center">
                  <div>
                    <div className="text-[11px] text-slate-500">Central</div>
                    <div className="font-bold text-[#0F2942]">{f.central_share_pct}%</div>
                  </div>
                  <div>
                    <div className="text-[11px] text-slate-500">State</div>
                    <div className="font-bold text-[#0D7377]">{f.state_share_pct}%</div>
                  </div>
                  <div>
                    <div className="text-[11px] text-slate-500">Local / Public</div>
                    <div className="font-bold text-slate-700">{f.beneficiary_share_pct}%</div>
                  </div>
                </div>

                <div>
                  <span className="font-semibold text-emerald-800">Eligible Components:</span>
                  <ul className="mt-1 list-inside list-disc space-y-0.5 text-slate-700">
                    {f.eligible_components.map((c) => <li key={c}>{c}</li>)}
                  </ul>
                </div>

                {f.prohibited_components.length > 0 && (
                  <div>
                    <span className="font-semibold text-red-700">Prohibited / Excluded:</span>
                    <ul className="mt-1 list-inside list-disc space-y-0.5 text-red-700">
                      {f.prohibited_components.map((p) => <li key={p}>{p}</li>)}
                    </ul>
                  </div>
                )}

                {f.convergence_notes && (
                  <div className="rounded bg-teal-50 p-2.5 text-teal-900">
                    <strong>Convergence Notes:</strong> {f.convergence_notes}
                  </div>
                )}
              </div>
            ))}
          </CardContent>
        </Card>
      </div>

      {/* Application Process, Documents & Sources */}
      <div className="grid gap-6 lg:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle>Application Process</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3 text-xs leading-relaxed text-slate-700">
            <p>{scheme.application_process}</p>
            <a
              href={scheme.application_url}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1 font-semibold text-[#0D7377] hover:underline"
            >
              Open Application Portal <ExternalLink className="h-3.5 w-3.5" />
            </a>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <FileText className="h-4 w-4 text-[#0D7377]" /> Required Documents
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-xs">
            {scheme.documents.map((d) => (
              <div key={d.id} className="flex items-start justify-between gap-2 rounded border border-slate-100 p-2">
                <div>
                  <div className="font-medium text-slate-800">{d.title}</div>
                  <div className="text-[11px] text-slate-500">{d.document_type}</div>
                </div>
                <CheckCircle2 className="h-4 w-4 shrink-0 text-[#0D7377]" />
              </div>
            ))}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <History className="h-4 w-4 text-[#0D7377]" /> Verification & Circular History
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-2.5 text-xs">
            {scheme.sources.map((src) => (
              <div key={src.id} className="rounded bg-slate-50 p-2">
                <div className="font-semibold text-[#0F2942]">{src.source_name}</div>
                <div className="text-[11px] text-slate-500">
                  Circular: {src.circular_number || "Official Portal"} • {src.published_date || "Verified"}
                </div>
              </div>
            ))}
            {scheme.verification_history.map((vh) => (
              <div key={vh.id} className="border-l-2 border-[#0D7377] pl-2.5">
                <div className="font-medium text-slate-800">
                  {vh.previous_status} → {vh.new_status}
                </div>
                <p className="text-[11px] text-slate-600">{vh.notes}</p>
                <span className="text-[10px] text-slate-400">{formatDate(vh.created_at)}</span>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>

      {/* Related Schemes */}
      {scheme.related_schemes.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Related Schemes in {scheme.sector}</CardTitle>
          </CardHeader>
          <CardContent className="grid gap-3 md:grid-cols-2 lg:grid-cols-4">
            {scheme.related_schemes.map((rel) => (
              <Link
                key={rel.id}
                to={`/schemes/${rel.id}`}
                className="rounded-lg border border-slate-200 p-3 hover:border-[#0D7377] hover:bg-slate-50"
              >
                <div className="text-[11px] font-semibold text-[#0D7377]">{rel.government_level}</div>
                <div className="mt-0.5 text-sm font-semibold text-[#0F2942]">{rel.name}</div>
                <div className="mt-1 line-clamp-2 text-xs text-slate-500">{rel.objective}</div>
              </Link>
            ))}
          </CardContent>
        </Card>
      )}

      {scheme.status === "Verification Required" && (
        <div className="flex items-center gap-3 rounded-xl border border-amber-300 bg-amber-50 p-4 text-xs text-amber-900">
          <ShieldAlert className="h-5 w-5 shrink-0 text-amber-700" />
          <span>
            <strong>Verification Notice:</strong> This scheme record is flagged as <em>Verification Required</em>.
            Confirm current financial year circulars and G.O.s with the nodal department before administrative sanction.
          </span>
        </div>
      )}
    </div>
  );
}
