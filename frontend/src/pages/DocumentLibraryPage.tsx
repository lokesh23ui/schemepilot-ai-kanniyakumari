import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { FileText, FolderOpen, Upload } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { formatDate } from "@/lib/utils";
import type { Project, SchemeSummary, UploadedDocument } from "@/types/api";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Select } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";

export function DocumentLibraryPage() {
  const queryClient = useQueryClient();
  const [projectId, setProjectId] = useState("");
  const [schemeId, setSchemeId] = useState("");
  const [error, setError] = useState<string | null>(null);

  const { data: documents = [], isLoading } = useQuery({
    queryKey: ["documents-all"],
    queryFn: () => apiFetch<UploadedDocument[]>("/api/compliance/documents"),
  });

  const { data: projects = [] } = useQuery({
    queryKey: ["projects"],
    queryFn: () => apiFetch<Project[]>("/api/projects"),
  });

  const { data: schemes = [] } = useQuery({
    queryKey: ["schemes"],
    queryFn: () => apiFetch<SchemeSummary[]>("/api/schemes"),
  });

  const uploadMutation = useMutation({
    mutationFn: async (file: File) => {
      const form = new FormData();
      form.append("file", file);
      if (projectId) form.append("project_id", projectId);
      if (schemeId) form.append("scheme_id", schemeId);
      return apiFetch<UploadedDocument>("/api/compliance/documents/upload", {
        method: "POST",
        body: form,
      });
    },
    onSuccess: () => {
      setError(null);
      queryClient.invalidateQueries({ queryKey: ["documents-all"] });
    },
    onError: (err) => {
      setError(err instanceof Error ? err.message : "Upload failed");
    },
  });

  const onFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    if (f) uploadMutation.mutate(f);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="flex items-center gap-2 text-2xl font-bold text-[#0F2942]">
          <FolderOpen className="h-6 w-6 text-[#0D7377]" /> Document Library & RAG Ingestion
        </h1>
        <p className="text-sm text-slate-600">
          Upload official circulars, Gram Sabha resolutions, or DPR drafts (PDF/TXT). Text is automatically extracted and indexed for compliance checks.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Upload Official Guideline or Project Document</CardTitle>
          <CardDescription>Maximum file size: 10 MB (.pdf or .txt)</CardDescription>
        </CardHeader>
        <CardContent className="grid gap-3 md:grid-cols-3">
          <Select value={projectId} onChange={(e) => setProjectId(e.target.value)}>
            <option value="">-- Associate with Project (Optional) --</option>
            {projects.map((p) => (
              <option key={p.id} value={p.id}>{p.title}</option>
            ))}
          </Select>

          <Select value={schemeId} onChange={(e) => setSchemeId(e.target.value)}>
            <option value="">-- Index into Scheme RAG (Optional) --</option>
            {schemes.map((s) => (
              <option key={s.id} value={s.id}>{s.name}</option>
            ))}
          </Select>

          <label className="flex cursor-pointer items-center justify-center gap-2 rounded-lg bg-[#0D7377] px-4 py-2 text-sm font-medium text-white hover:bg-[#0b5f63]">
            <Upload className="h-4 w-4" />
            <span>{uploadMutation.isPending ? "Extracting & Indexing..." : "Upload PDF / TXT"}</span>
            <input type="file" accept=".pdf,.txt" className="hidden" onChange={onFileSelect} />
          </label>
          {error && <p className="text-xs text-red-600 md:col-span-3">{error}</p>}
        </CardContent>
      </Card>

      {isLoading ? (
        <div className="py-12 text-center text-sm text-slate-500">Loading documents...</div>
      ) : documents.length === 0 ? (
        <Card>
          <CardContent className="py-12 text-center text-sm text-slate-500">
            No supporting PDFs uploaded yet. Upload a document above to test live PDF text extraction and RAG chunking.
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {documents.map((doc) => (
            <Card key={doc.id}>
              <CardContent className="p-5 text-xs">
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <FileText className="h-4 w-4 text-[#0D7377]" />
                    <span className="text-sm font-bold text-[#0F2942]">{doc.filename}</span>
                  </div>
                  <Badge variant="outline">{doc.page_count} page(s)</Badge>
                </div>
                <div className="mt-1 text-slate-500">
                  {(doc.file_size_bytes / 1024).toFixed(1)} KB • Uploaded {formatDate(doc.created_at)}
                </div>
                <div className="mt-3 rounded-lg bg-slate-50 p-3 font-mono text-[11px] leading-relaxed text-slate-700">
                  {doc.extracted_preview}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
