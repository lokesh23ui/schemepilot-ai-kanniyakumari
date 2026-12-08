import { useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useNavigate } from "react-router-dom";
import {
  Bookmark,
  ExternalLink,
  Filter,
  Scale,
  Search,
  Sparkles,
} from "lucide-react";
import { apiFetch } from "@/lib/api";
import { formatDate, formatINR } from "@/lib/utils";
import type { SchemeSummary } from "@/types/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input, Select } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { StatusBadge } from "@/components/common/StatusBadge";

export function SchemeUniversePage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const [q, setQ] = useState("");
  const [level, setLevel] = useState("");
  const [sector, setSector] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [department, setDepartment] = useState("");
  const [beneficiary, setBeneficiary] = useState("");
  const [assistanceType, setAssistanceType] = useState("");
  const [bookmarkedOnly, setBookmarkedOnly] = useState(false);
  const [compareIds, setCompareIds] = useState<string[]>([]);

  const queryString = useMemo(() => {
    const params = new URLSearchParams();
    if (q.trim()) params.set("q", q.trim());
    if (level) params.set("government_level", level);
    if (sector) params.set("sector", sector);
    if (statusFilter) params.set("status", statusFilter);
    if (department.trim()) params.set("department", department.trim());
    if (beneficiary.trim()) params.set("beneficiary", beneficiary.trim());
    if (assistanceType) params.set("assistance_type", assistanceType);
    if (bookmarkedOnly) params.set("bookmarked_only", "true");
    return params.toString();
  }, [q, level, sector, statusFilter, department, beneficiary, assistanceType, bookmarkedOnly]);

  const { data: schemes = [], isLoading } = useQuery({
    queryKey: ["schemes", queryString],
    queryFn: () => apiFetch<SchemeSummary[]>(`/api/schemes${queryString ? `?${queryString}` : ""}`),
  });

  const bookmarkMutation = useMutation({
    mutationFn: ({ id, currentlyBookmarked }: { id: string; currentlyBookmarked: boolean }) =>
      apiFetch(`/api/schemes/${id}/bookmark`, {
        method: currentlyBookmarked ? "DELETE" : "POST",
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["schemes"] });
    },
  });

  const toggleCompare = (id: string) => {
    setCompareIds((prev) => {
      if (prev.includes(id)) return prev.filter((x) => x !== id);
      if (prev.length >= 3) return prev;
      return [...prev, id];
    });
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-[#0F2942]">Scheme Universe</h1>
          <p className="text-sm text-slate-600">
            Verified Central Government and Tamil Nadu Government scheme catalogue with official source traceability.
          </p>
        </div>
        <Link to="/explorer">
          <Button variant="teal">
            <Sparkles className="h-4 w-4" /> AI Scheme Explorer
          </Button>
        </Link>
      </div>

      {/* Filters Card */}
      <Card>
        <CardContent className="p-4">
          <div className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-slate-500">
            <Filter className="h-3.5 w-3.5" /> Search & Multi-Attribute Filters
          </div>
          <div className="grid gap-3 md:grid-cols-3 lg:grid-cols-4">
            <div className="relative md:col-span-2">
              <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
              <Input
                className="pl-9"
                placeholder="Search by scheme name, code, keyword, solar, water, panchayat..."
                value={q}
                onChange={(e) => setQ(e.target.value)}
              />
            </div>
            <Select value={level} onChange={(e) => setLevel(e.target.value)}>
              <option value="">All Government Levels</option>
              <option value="Central">Central Government</option>
              <option value="Tamil Nadu">Tamil Nadu Government</option>
            </Select>
            <Select value={sector} onChange={(e) => setSector(e.target.value)}>
              <option value="">All Sectors</option>
              <option value="Renewable Energy">Renewable Energy</option>
              <option value="Rural Infrastructure & Governance">Rural Infrastructure & Governance</option>
              <option value="Drinking Water & Sanitation">Drinking Water & Sanitation</option>
              <option value="Sanitation & Waste Management">Sanitation & Waste Management</option>
              <option value="Education & Social Infrastructure">Education & Social Infrastructure</option>
              <option value="Rural Housing">Rural Housing</option>
              <option value="Rural Roads & Connectivity">Rural Roads & Connectivity</option>
              <option value="Urban Infrastructure & Governance">Urban Infrastructure & Governance</option>
            </Select>
            <Select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
              <option value="">All Statuses</option>
              <option value="Active">Active</option>
              <option value="Verification Required">Verification Required</option>
              <option value="Under Revision">Under Revision</option>
              <option value="Closed">Closed</option>
            </Select>
            <Input
              placeholder="Filter department / ministry..."
              value={department}
              onChange={(e) => setDepartment(e.target.value)}
            />
            <Input
              placeholder="Filter beneficiary (e.g. Panchayat, School)..."
              value={beneficiary}
              onChange={(e) => setBeneficiary(e.target.value)}
            />
            <Select value={assistanceType} onChange={(e) => setAssistanceType(e.target.value)}>
              <option value="">All Assistance Types</option>
              <option value="Grant">Grants (Tied / Untied / State)</option>
              <option value="Subsidy">Subsidy (CFA)</option>
              <option value="Wage">Wage + Material Convergence</option>
            </Select>
          </div>

          <div className="mt-3 flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-3">
            <label className="flex cursor-pointer items-center gap-2 text-xs font-medium text-slate-700">
              <input
                type="checkbox"
                checked={bookmarkedOnly}
                onChange={(e) => setBookmarkedOnly(e.target.checked)}
                className="rounded border-slate-300"
              />
              Show bookmarked schemes only
            </label>
            <div className="flex items-center gap-3">
              <span className="text-xs text-slate-500">Showing {schemes.length} verified records</span>
              {(q || level || sector || statusFilter || department || beneficiary || assistanceType || bookmarkedOnly) && (
                <Button
                  size="sm"
                  variant="ghost"
                  onClick={() => {
                    setQ("");
                    setLevel("");
                    setSector("");
                    setStatusFilter("");
                    setDepartment("");
                    setBeneficiary("");
                    setAssistanceType("");
                    setBookmarkedOnly(false);
                  }}
                >
                  Reset Filters
                </Button>
              )}
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Compare Bar */}
      {compareIds.length > 0 && (
        <div className="sticky top-16 z-20 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-teal-300 bg-teal-50 px-4 py-3 shadow-sm">
          <div className="flex items-center gap-2 text-sm font-medium text-[#0F2942]">
            <Scale className="h-4 w-4 text-[#0D7377]" />
            <span>{compareIds.length} of 3 schemes selected for side-by-side comparison</span>
          </div>
          <div className="flex items-center gap-2">
            <Button size="sm" variant="outline" onClick={() => setCompareIds([])}>
              Clear
            </Button>
            <Button
              size="sm"
              variant="teal"
              onClick={() => navigate(`/schemes/compare?ids=${compareIds.join(",")}`)}
            >
              Compare Now
            </Button>
          </div>
        </div>
      )}

      {/* Scheme Grid */}
      {isLoading ? (
        <div className="py-12 text-center text-sm text-slate-500">Loading verified schemes...</div>
      ) : schemes.length === 0 ? (
        <Card>
          <CardContent className="py-12 text-center text-sm text-slate-500">
            No schemes match the active filters. Try clearing one or more filters.
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {schemes.map((s) => {
            const fd = s.funding_details?.[0];
            const isSelectedForCompare = compareIds.includes(s.id);
            return (
              <Card key={s.id} className="flex flex-col justify-between transition-shadow hover:shadow-md">
                <CardContent className="p-5">
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex flex-wrap items-center gap-1.5">
                      <Badge variant={s.government_level === "Central" ? "default" : "teal"}>
                        {s.government_level}
                      </Badge>
                      <StatusBadge status={s.status} />
                      {s.is_illustrative && <Badge variant="outline">Illustrative</Badge>}
                    </div>
                    <button
                      type="button"
                      onClick={() => bookmarkMutation.mutate({ id: s.id, currentlyBookmarked: s.is_bookmarked })}
                      className="rounded p-1 text-slate-400 hover:bg-slate-100 hover:text-[#0D7377] cursor-pointer"
                      title={s.is_bookmarked ? "Remove bookmark" : "Bookmark scheme"}
                    >
                      <Bookmark className={`h-4 w-4 ${s.is_bookmarked ? "fill-[#0D7377] text-[#0D7377]" : ""}`} />
                    </button>
                  </div>

                  <Link to={`/schemes/${s.id}`} className="mt-3 block">
                    <div className="text-[11px] font-semibold text-slate-400">{s.code} • {s.sector}</div>
                    <h3 className="mt-0.5 text-base font-bold text-[#0F2942] hover:text-[#0D7377]">{s.name}</h3>
                  </Link>
                  <p className="mt-1 text-xs font-medium text-slate-500">{s.ministry_or_department}</p>
                  <p className="mt-2 line-clamp-3 text-xs leading-relaxed text-slate-600">{s.objective}</p>

                  {fd && (
                    <div className="mt-3 rounded-lg border border-slate-100 bg-slate-50 p-2.5 text-xs">
                      <div className="font-semibold text-[#0F2942]">{fd.assistance_type}</div>
                      <div className="mt-0.5 text-slate-600">{fd.funding_pattern}</div>
                      <div className="mt-0.5 text-[11px] text-slate-500">
                        Ceiling: {formatINR(fd.financial_ceiling_inr)}
                      </div>
                    </div>
                  )}
                </CardContent>

                <div className="flex items-center justify-between border-t border-slate-100 px-5 py-3 text-xs">
                  <label className="flex cursor-pointer items-center gap-1.5 font-medium text-slate-700">
                    <input
                      type="checkbox"
                      checked={isSelectedForCompare}
                      onChange={() => toggleCompare(s.id)}
                      disabled={!isSelectedForCompare && compareIds.length >= 3}
                    />
                    Compare
                  </label>
                  <div className="flex items-center gap-3">
                    <a
                      href={s.official_source_url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 text-slate-500 hover:text-[#0F2942]"
                    >
                      Source <ExternalLink className="h-3 w-3" />
                    </a>
                    <Link to={`/schemes/${s.id}`} className="font-semibold text-[#0D7377] hover:underline">
                      Full Details →
                    </Link>
                  </div>
                </div>
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
}
