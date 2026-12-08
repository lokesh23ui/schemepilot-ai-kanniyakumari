import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link, useSearchParams } from "react-router-dom";
import { Scale } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { formatINR } from "@/lib/utils";
import type { SchemeDetail, SchemeSummary } from "@/types/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Select } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { StatusBadge } from "@/components/common/StatusBadge";

export function SchemeComparePage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialIds = (searchParams.get("ids") || "").split(",").filter(Boolean).slice(0, 3);
  const [selectedIds, setSelectedIds] = useState<string[]>(initialIds);

  const { data: allSchemes = [] } = useQuery({
    queryKey: ["schemes-all-for-compare"],
    queryFn: () => apiFetch<SchemeSummary[]>("/api/schemes"),
  });

  const activeIds = selectedIds.length > 0 ? selectedIds : allSchemes.slice(0, 3).map((s) => s.id);

  const { data: compared = [], isLoading } = useQuery({
    queryKey: ["schemes-compare", activeIds.join(",")],
    queryFn: () => apiFetch<SchemeDetail[]>(`/api/schemes/compare?ids=${activeIds.join(",")}`),
    enabled: activeIds.length > 0,
  });

  const handleSlotChange = (slotIdx: number, newId: string) => {
    const next = [...activeIds];
    next[slotIdx] = newId;
    const dedup = Array.from(new Set(next.filter(Boolean))).slice(0, 3);
    setSelectedIds(dedup);
    setSearchParams({ ids: dedup.join(",") });
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="flex items-center gap-2 text-2xl font-bold text-[#0F2942]">
          <Scale className="h-6 w-6 text-[#0D7377]" /> Side-by-Side Scheme Comparison
        </h1>
        <p className="text-sm text-slate-600">
          Compare up to three Central or Tamil Nadu schemes across funding pattern, ceilings, eligibility, and convergence rules.
        </p>
      </div>

      {/* Selector */}
      <Card>
        <CardContent className="grid gap-3 p-4 md:grid-cols-3">
          {[0, 1, 2].map((slot) => (
            <div key={slot}>
              <label className="mb-1 block text-xs font-medium text-slate-500">Scheme Slot {slot + 1}</label>
              <Select
                value={activeIds[slot] || ""}
                onChange={(e) => handleSlotChange(slot, e.target.value)}
              >
                <option value="">-- Select Scheme --</option>
                {allSchemes.map((s) => (
                  <option key={s.id} value={s.id}>
                    [{s.government_level}] {s.name}
                  </option>
                ))}
              </Select>
            </div>
          ))}
        </CardContent>
      </Card>

      {isLoading ? (
        <div className="py-12 text-center text-sm text-slate-500">Loading comparison matrix...</div>
      ) : (
        <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white">
          <table className="w-full min-w-[720px] border-collapse text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50">
                <th className="w-44 p-4 font-semibold text-slate-600">Comparison Parameter</th>
                {compared.map((s) => (
                  <th key={s.id} className="p-4 align-top">
                    <div className="flex flex-wrap gap-1.5">
                      <Badge variant={s.government_level === "Central" ? "default" : "teal"}>
                        {s.government_level}
                      </Badge>
                      <StatusBadge status={s.status} />
                    </div>
                    <Link to={`/schemes/${s.id}`} className="mt-2 block text-sm font-bold text-[#0F2942] hover:underline">
                      {s.name}
                    </Link>
                    <div className="text-[11px] font-normal text-slate-500">{s.code}</div>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              <tr>
                <td className="bg-slate-50/70 p-4 font-semibold text-slate-700">Ministry / Dept</td>
                {compared.map((s) => <td key={s.id} className="p-4 text-slate-700">{s.ministry_or_department}</td>)}
              </tr>
              <tr>
                <td className="bg-slate-50/70 p-4 font-semibold text-slate-700">Sector</td>
                {compared.map((s) => <td key={s.id} className="p-4 text-slate-700">{s.sector}</td>)}
              </tr>
              <tr>
                <td className="bg-slate-50/70 p-4 font-semibold text-slate-700">Funding Pattern</td>
                {compared.map((s) => (
                  <td key={s.id} className="p-4 font-medium text-[#0F2942]">
                    {s.funding_details[0]?.funding_pattern || "Verify G.O."}
                  </td>
                ))}
              </tr>
              <tr>
                <td className="bg-slate-50/70 p-4 font-semibold text-slate-700">Financial Ceiling</td>
                {compared.map((s) => (
                  <td key={s.id} className="p-4">
                    <div className="font-semibold text-[#0D7377]">
                      {formatINR(s.funding_details[0]?.financial_ceiling_inr)}
                    </div>
                    <div className="mt-1 text-slate-500">{s.funding_details[0]?.ceiling_description}</div>
                  </td>
                ))}
              </tr>
              <tr>
                <td className="bg-slate-50/70 p-4 font-semibold text-slate-700">Eligible Beneficiaries</td>
                {compared.map((s) => <td key={s.id} className="p-4 text-slate-700">{s.beneficiaries}</td>)}
              </tr>
              <tr>
                <td className="bg-slate-50/70 p-4 font-semibold text-slate-700">Key Eligibility Rules</td>
                {compared.map((s) => (
                  <td key={s.id} className="p-4">
                    <ul className="list-inside list-disc space-y-1 text-slate-700">
                      {s.eligibility_rules.map((r) => (
                        <li key={r.id}><strong>{r.rule_title}:</strong> {r.condition_text}</li>
                      ))}
                    </ul>
                  </td>
                ))}
              </tr>
              <tr>
                <td className="bg-slate-50/70 p-4 font-semibold text-slate-700">Convergence Notes</td>
                {compared.map((s) => (
                  <td key={s.id} className="p-4 text-slate-700">
                    {s.funding_details[0]?.convergence_notes || "Check guidelines"}
                  </td>
                ))}
              </tr>
              <tr>
                <td className="bg-slate-50/70 p-4 font-semibold text-slate-700">Required Documents</td>
                {compared.map((s) => (
                  <td key={s.id} className="p-4">
                    <ul className="list-inside list-disc space-y-1 text-slate-700">
                      {s.documents.map((d) => <li key={d.id}>{d.title}</li>)}
                    </ul>
                  </td>
                ))}
              </tr>
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
