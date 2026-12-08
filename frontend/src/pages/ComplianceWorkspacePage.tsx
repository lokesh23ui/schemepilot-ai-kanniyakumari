import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useSearchParams } from "react-router-dom";
import { ExternalLink, FileCheck2, ShieldAlert, Upload } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { formatDate } from "@/lib/utils";
import type { ComplianceAssessment, Project, SchemeSummary, UploadedDocument } from "@/types/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Select, Textarea } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { StatusBadge } from "@/components/common/StatusBadge";

export function ComplianceWorkspacePage() {
  const [searchParams] = useSearchParams();
  const queryClient = useQueryClient();

  const [projectId, setProjectId] = useState(searchParams.get("projectId") || "");
  const [schemeId, setSchemeId] = useState(searchParams.get("schemeId") || "");
  const [uploadedDocId, setUploadedDocId] = useState("");
  const [notes, setNotes] = useState("Gram Sabha resolution approved; awaiting Block Engineer technical estimate.");
  const [confirmNonDup, setConfirmNonDup] = useState(true);
  const [uploadError, setUploadError] = useState<string | null>(null);

  const { data: projects = [] } = useQuery({
    queryKey: ["projects"],
    queryFn: () => apiFetch<Project[]>("/api/projects"),
  });

  const { data: schemes = [] } = useQuery({
    queryKey: ["schemes"],
    queryFn: () => apiFetch<SchemeSummary[]>("/api/schemes"),
  });

  const activeProjectId = projectId || projects[0]?.id || "";
  const activeSchemeId = schemeId || schemes[0]?.id || "";

  const { data: documents = [] } = useQuery({
    queryKey: ["documents", activeProjectId],
    queryFn: () => apiFetch<UploadedDocument[]>(`/api/compliance/documents?project_id=${activeProjectId}`),
    enabled: Boolean(activeProjectId),
  });

  const { data: assessments = [] } = useQuery({
    queryKey: ["compliance-assessments", activeProjectId],
    queryFn: () => apiFetch<ComplianceAssessment[]>(`/api/compliance/assessments?project_id=${activeProjectId}`),
    enabled: Boolean(activeProjectId),
  });

  const uploadMutation = useMutation({
    mutationFn: async (file: File) => {
      const form = new FormData();
      form.append("file", file);
      if (activeProjectId) form.append("project_id", activeProjectId);
      if (activeSchemeId) form.append("scheme_id", activeSchemeId);
      return apiFetch<UploadedDocument>("/api/compliance/documents/upload", {
        method: "POST",
        body: form,
      });
    },
    onSuccess: (doc) => {
      setUploadedDocId(doc.id);
      setUploadError(null);
      queryClient.invalidateQueries({ queryKey: ["documents"] });
    },
    onError: (err) => {
      setUploadError(err instanceof Error ? err.message : "Upload failed");
    },
  });

  const evaluateMutation = useMutation({
    mutationFn: () =>
      apiFetch<ComplianceAssessment>("/api/compliance/evaluate", {
        method: "POST",
        body: JSON.stringify({
          project_id: activeProjectId,
          scheme_id: activeSchemeId,
          uploaded_document_id: uploadedDocId || undefined,
          additional_notes: notes,
          confirmed_inputs: {
            non_duplication: confirmNonDup,
          },
        }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["compliance-assessments"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard-analytics"] });
    },
  });

  const latestAssessment = evaluateMutation.data || assessments[0];

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) uploadMutation.mutate(file);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="flex items-center gap-2 text-2xl font-bold text-[#0F2942]">
          <FileCheck2 className="h-6 w-6 text-[#0D7377]" /> AI Eligibility & Compliance Engine
        </h1>
        <p className="text-sm text-slate-600">
          Audit proposals against official scheme guidelines and uploaded PDF documents. Insufficient evidence defaults to <strong>Needs Verification</strong>.
        </p>
      </div>

      {/* Mandatory Authority Notice */}
      <div className="flex items-start gap-3 rounded-xl border border-amber-300 bg-amber-50 p-4 text-xs text-amber-950">
        <ShieldAlert className="mt-0.5 h-5 w-5 shrink-0 text-amber-700" />
        <div>
          <strong>Statutory Decision-Support Notice:</strong> SchemePilot AI never invents policy provisions. All Pass / Fail / Needs Verification outputs are advisory checks mapped to official source documents. Final technical and administrative approval rests strictly with the competent Government authority.
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        {/* Controls */}
        <Card className="lg:col-span-5">
          <CardHeader>
            <CardTitle>Run Scheme Compliance Audit</CardTitle>
            <CardDescription>Select project, target scheme, and optional supporting PDF/TXT document</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4 text-xs">
            <div>
              <label className="mb-1 block font-medium text-slate-700">Project</label>
              <Select value={activeProjectId} onChange={(e) => setProjectId(e.target.value)}>
                {projects.map((p) => (
                  <option key={p.id} value={p.id}>{p.title}</option>
                ))}
              </Select>
            </div>

            <div>
              <label className="mb-1 block font-medium text-slate-700">Target Scheme to Audit</label>
              <Select value={activeSchemeId} onChange={(e) => setSchemeId(e.target.value)}>
                {schemes.map((s) => (
                  <option key={s.id} value={s.id}>[{s.government_level}] {s.name}</option>
                ))}
              </Select>
            </div>

            <div>
              <label className="mb-1 block font-medium text-slate-700">Upload Supporting Document (PDF or TXT)</label>
              <label className="flex cursor-pointer items-center justify-center gap-2 rounded-lg border border-dashed border-slate-300 bg-slate-50 px-4 py-3 text-slate-600 hover:border-[#0D7377] hover:bg-teal-50/40">
                <Upload className="h-4 w-4 text-[#0D7377]" />
                <span>{uploadMutation.isPending ? "Extracting text..." : "Choose PDF / TXT file to upload & extract"}</span>
                <input type="file" accept=".pdf,.txt" className="hidden" onChange={handleFileChange} />
              </label>
              {uploadError && <p className="mt-1 text-red-600">{uploadError}</p>}
            </div>

            {documents.length > 0 && (
              <div>
                <label className="mb-1 block font-medium text-slate-700">Attach Uploaded Document</label>
                <Select value={uploadedDocId} onChange={(e) => setUploadedDocId(e.target.value)}>
                  <option value="">-- Optional: Select uploaded PDF --</option>
                  {documents.map((d) => (
                    <option key={d.id} value={d.id}>
                      {d.filename} ({d.page_count} pg)
                    </option>
                  ))}
                </Select>
              </div>
            )}

            <div>
              <label className="mb-1 block font-medium text-slate-700">Officer Field Notes</label>
              <Textarea value={notes} onChange={(e) => setNotes(e.target.value)} />
            </div>

            <label className="flex cursor-pointer items-center gap-2 font-medium text-slate-700">
              <input
                type="checkbox"
                checked={confirmNonDup}
                onChange={(e) => setConfirmNonDup(e.target.checked)}
              />
              Confirm Non-Duplication & No Double-Dipping Declaration
            </label>

            <Button
              variant="teal"
              className="w-full"
              onClick={() => evaluateMutation.mutate()}
              disabled={!activeProjectId || !activeSchemeId || evaluateMutation.isPending}
            >
              {evaluateMutation.isPending ? "Evaluating Compliance..." : "Run Compliance Assessment"}
            </Button>
          </CardContent>
        </Card>

        {/* Compliance Report */}
        <Card className="lg:col-span-7">
          <CardHeader>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <CardTitle>Explainable Compliance Report</CardTitle>
                <CardDescription>
                  {latestAssessment
                    ? `${latestAssessment.scheme_name || "Scheme"} • Assessed ${formatDate(latestAssessment.created_at)}`
                    : "Run an assessment to inspect checklist items"}
                </CardDescription>
              </div>
              {latestAssessment && <StatusBadge status={latestAssessment.overall_status} />}
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            {latestAssessment ? (
              <>
                <div className="rounded-lg bg-slate-50 p-3 text-xs text-slate-800">
                  {latestAssessment.summary}
                </div>

                <div className="space-y-3">
                  {latestAssessment.checklist_items.map((item) => (
                    <div key={item.id} className="rounded-lg border border-slate-200 p-3.5 text-xs">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <span className="font-bold text-[#0F2942]">{item.requirement}</span>
                        <StatusBadge status={item.result} />
                      </div>
                      <p className="mt-1.5 text-slate-700">{item.explanation}</p>
                      <div className="mt-2 rounded bg-slate-50 p-2 text-[11px] text-slate-600">
                        <strong>Evidence:</strong> {item.supporting_evidence}
                      </div>
                      <div className="mt-1.5 flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-500">
                        <span>Guideline Section: {item.guideline_section}</span>
                        <a
                          href={item.source_reference}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 font-medium text-[#0D7377] hover:underline"
                        >
                          Official Reference <ExternalLink className="h-3 w-3" />
                        </a>
                      </div>
                    </div>
                  ))}
                </div>
              </>
            ) : (
              <div className="py-12 text-center text-sm text-slate-500">
                No compliance assessment selected yet. Click "Run Compliance Assessment" on the left.
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
