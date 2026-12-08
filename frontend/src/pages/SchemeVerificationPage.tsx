import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { CheckCircle2, PlusCircle, ShieldAlert, UserCheck } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { formatDate } from "@/lib/utils";
import { useAuth } from "@/context/AuthContext";
import type { SchemeSummary } from "@/types/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Select, Textarea } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { StatusBadge } from "@/components/common/StatusBadge";

export function SchemeVerificationPage() {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const isAdmin = user?.role?.name === "admin";

  const [selectedSchemeId, setSelectedSchemeId] = useState("");
  const [newStatus, setNewStatus] = useState("Active");
  const [notes, setNotes] = useState("Verified against official State/Central circular.");
  const [sourceUrl, setSourceUrl] = useState("");
  const [feedback, setFeedback] = useState<string | null>(null);

  // Add new scheme quick form
  const [showAdd, setShowAdd] = useState(false);
  const [code, setCode] = useState("");
  const [name, setName] = useState("");
  const [level, setLevel] = useState("Tamil Nadu");
  const [ministry, setMinistry] = useState("");
  const [sector, setSector] = useState("Renewable Energy");
  const [objective, setObjective] = useState("");
  const [officialUrl, setOfficialUrl] = useState("https://www.tn.gov.in");

  const { data: schemes = [] } = useQuery({
    queryKey: ["schemes"],
    queryFn: () => apiFetch<SchemeSummary[]>("/api/schemes"),
  });

  const verifyMutation = useMutation({
    mutationFn: () =>
      apiFetch(`/api/schemes/${selectedSchemeId || schemes[0]?.id}/verify`, {
        method: "POST",
        body: JSON.stringify({
          status: newStatus,
          notes,
          source_url: sourceUrl.trim() || undefined,
        }),
      }),
    onSuccess: () => {
      setFeedback("Scheme verification status updated and logged to verification history.");
      queryClient.invalidateQueries({ queryKey: ["schemes"] });
      queryClient.invalidateQueries({ queryKey: ["admin-outdated"] });
      queryClient.invalidateQueries({ queryKey: ["admin-logs"] });
    },
  });

  const createSchemeMutation = useMutation({
    mutationFn: () =>
      apiFetch("/api/schemes", {
        method: "POST",
        body: JSON.stringify({
          code: code.trim(),
          name: name.trim(),
          government_level: level,
          ministry_or_department: ministry.trim(),
          sector,
          category: "State/Central Program",
          objective: objective.trim(),
          description: objective.trim(),
          beneficiaries: "Eligible local bodies / beneficiaries as per notified G.O.",
          application_process: "Submit proposal through official department portal.",
          application_url: officialUrl.trim(),
          official_source_url: officialUrl.trim(),
          status: "Verification Required",
          is_illustrative: false,
          tags: [sector.toLowerCase(), level.toLowerCase()],
          eligibility_rules: [],
          funding_details: [],
          documents: [],
          sources: [{ source_name: ministry.trim(), source_url: officialUrl.trim() }],
        }),
      }),
    onSuccess: () => {
      setFeedback("New scheme record added and indexed into RAG.");
      setShowAdd(false);
      setCode("");
      setName("");
      setMinistry("");
      setObjective("");
      queryClient.invalidateQueries({ queryKey: ["schemes"] });
    },
  });

  if (!isAdmin) {
    return (
      <Card className="border-amber-300 bg-amber-50">
        <CardContent className="flex items-center gap-3 p-6 text-sm text-amber-950">
          <ShieldAlert className="h-5 w-5 shrink-0 text-amber-700" />
          <span>Administrator privileges are required to modify or verify official scheme records.</span>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold text-[#0F2942]">
            <UserCheck className="h-6 w-6 text-[#0D7377]" /> Scheme Verification & Source Management
          </h1>
          <p className="text-sm text-slate-600">
            Verify source URLs, approve scheme status updates, and add new official records.
          </p>
        </div>
        <Button variant="teal" onClick={() => setShowAdd((v) => !v)}>
          <PlusCircle className="h-4 w-4" /> {showAdd ? "Close Form" : "Add New Scheme Record"}
        </Button>
      </div>

      {feedback && (
        <div className="flex items-center gap-2 rounded-xl border border-emerald-300 bg-emerald-50 px-4 py-3 text-xs text-emerald-900">
          <CheckCircle2 className="h-4 w-4 text-emerald-600" /> {feedback}
        </div>
      )}

      {showAdd && (
        <Card>
          <CardHeader>
            <CardTitle>Create New Scheme Record</CardTitle>
            <CardDescription>New schemes default to Verification Required until circular review is completed.</CardDescription>
          </CardHeader>
          <CardContent className="grid gap-3 text-xs md:grid-cols-2">
            <Input placeholder="Scheme Code (e.g. TN-SOLAR-2026)" value={code} onChange={(e) => setCode(e.target.value)} />
            <Input placeholder="Official Scheme Name" value={name} onChange={(e) => setName(e.target.value)} />
            <Select value={level} onChange={(e) => setLevel(e.target.value)}>
              <option value="Central">Central</option>
              <option value="Tamil Nadu">Tamil Nadu</option>
            </Select>
            <Input placeholder="Ministry or Department" value={ministry} onChange={(e) => setMinistry(e.target.value)} />
            <Input placeholder="Sector" value={sector} onChange={(e) => setSector(e.target.value)} />
            <Input placeholder="Official Source URL (https://...)" value={officialUrl} onChange={(e) => setOfficialUrl(e.target.value)} />
            <div className="md:col-span-2">
              <Textarea placeholder="Scheme Objective & Scope..." value={objective} onChange={(e) => setObjective(e.target.value)} />
            </div>
            <div className="md:col-span-2">
              <Button
                variant="default"
                onClick={() => createSchemeMutation.mutate()}
                disabled={!code || !name || !ministry || !objective || createSchemeMutation.isPending}
              >
                {createSchemeMutation.isPending ? "Saving..." : "Save & Index Scheme"}
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      <div className="grid gap-6 lg:grid-cols-12">
        <Card className="lg:col-span-5">
          <CardHeader>
            <CardTitle>Approve / Update Verification Status</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3 text-xs">
            <div>
              <label className="mb-1 block font-medium text-slate-700">Scheme</label>
              <Select value={selectedSchemeId || schemes[0]?.id || ""} onChange={(e) => setSelectedSchemeId(e.target.value)}>
                {schemes.map((s) => (
                  <option key={s.id} value={s.id}>[{s.status}] {s.name}</option>
                ))}
              </Select>
            </div>
            <div>
              <label className="mb-1 block font-medium text-slate-700">Verification Status</label>
              <Select value={newStatus} onChange={(e) => setNewStatus(e.target.value)}>
                <option value="Active">Active</option>
                <option value="Verification Required">Verification Required</option>
                <option value="Under Revision">Under Revision</option>
                <option value="Closed">Closed</option>
              </Select>
            </div>
            <div>
              <label className="mb-1 block font-medium text-slate-700">Updated Official Source URL (Optional)</label>
              <Input value={sourceUrl} onChange={(e) => setSourceUrl(e.target.value)} placeholder="https://..." />
            </div>
            <div>
              <label className="mb-1 block font-medium text-slate-700">Verification Notes / G.O. Reference</label>
              <Textarea value={notes} onChange={(e) => setNotes(e.target.value)} />
            </div>
            <Button variant="teal" className="w-full" onClick={() => verifyMutation.mutate()} disabled={verifyMutation.isPending}>
              {verifyMutation.isPending ? "Updating..." : "Record Verification Update"}
            </Button>
          </CardContent>
        </Card>

        <Card className="lg:col-span-7">
          <CardHeader>
            <CardTitle>All Catalogue Schemes & Verification Dates</CardTitle>
          </CardHeader>
          <CardContent className="max-h-[480px] space-y-2 overflow-y-auto text-xs">
            {schemes.map((s) => (
              <div
                key={s.id}
                onClick={() => setSelectedSchemeId(s.id)}
                className="flex cursor-pointer flex-wrap items-center justify-between gap-2 rounded-lg border border-slate-200 p-3 hover:bg-slate-50"
              >
                <div>
                  <div className="font-semibold text-[#0F2942]">{s.name}</div>
                  <div className="text-slate-500">{s.code} • Verified {formatDate(s.last_verified_at)}</div>
                </div>
                <div className="flex items-center gap-2">
                  <Badge variant="outline">{s.government_level}</Badge>
                  <StatusBadge status={s.status} />
                </div>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
