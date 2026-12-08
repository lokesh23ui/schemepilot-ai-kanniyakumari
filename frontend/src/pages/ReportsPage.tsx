import { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { Download, FileText } from "lucide-react";
import { apiFetch, downloadPdf } from "@/lib/api";
import { formatDate, formatINR } from "@/lib/utils";
import type { Project, ReportRecord } from "@/types/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

export function ReportsPage() {
  const queryClient = useQueryClient();
  const [downloadingId, setDownloadingId] = useState<string | null>(null);

  const { data: projects = [] } = useQuery({
    queryKey: ["projects"],
    queryFn: () => apiFetch<Project[]>("/api/projects"),
  });

  const { data: reports = [], isLoading } = useQuery({
    queryKey: ["reports"],
    queryFn: () => apiFetch<ReportRecord[]>("/api/roadmaps/reports/all"),
  });

  const handleDownload = async (projectId: string, title: string) => {
    setDownloadingId(projectId);
    try {
      await downloadPdf(`/api/roadmaps/${projectId}/export/pdf`, `SchemePilot_${title.slice(0, 28)}.pdf`);
      queryClient.invalidateQueries({ queryKey: ["reports"] });
    } finally {
      setDownloadingId(null);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="flex items-center gap-2 text-2xl font-bold text-[#0F2942]">
          <FileText className="h-6 w-6 text-[#0D7377]" /> Reports & Executive DPR Exports
        </h1>
        <p className="text-sm text-slate-600">
          Generate and download print-ready PDF funding convergence, compliance, and implementation roadmap briefs.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Generate Project PDF Report</CardTitle>
          <CardDescription>Select any analysed project to export an official structured PDF</CardDescription>
        </CardHeader>
        <CardContent className="space-y-3">
          {projects.map((p) => (
            <div key={p.id} className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-200 p-4 text-xs">
              <div>
                <div className="text-sm font-bold text-[#0F2942]">{p.title}</div>
                <div className="mt-0.5 text-slate-500">
                  {p.location} • {p.sector} • Budget: {formatINR(p.estimated_budget_inr)}
                </div>
              </div>
              <div className="flex items-center gap-2">
                <Link to={`/planner/${p.id}/results`}>
                  <Button size="sm" variant="outline">View Analysis</Button>
                </Link>
                <Button
                  size="sm"
                  variant="teal"
                  onClick={() => handleDownload(p.id, p.title)}
                  disabled={downloadingId === p.id}
                >
                  <Download className="h-4 w-4" />
                  {downloadingId === p.id ? "Generating..." : "Download PDF"}
                </Button>
              </div>
            </div>
          ))}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Generated Report Log</CardTitle>
          <CardDescription>Tracked report generation & PDF export history</CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="py-6 text-center text-sm text-slate-500">Loading report history...</div>
          ) : reports.length === 0 ? (
            <div className="py-6 text-center text-sm text-slate-500">No reports generated yet.</div>
          ) : (
            <div className="space-y-2">
              {reports.map((rep) => (
                <div key={rep.id} className="flex flex-wrap items-center justify-between gap-2 rounded border border-slate-100 p-3 text-xs">
                  <div>
                    <span className="font-semibold text-[#0F2942]">{rep.title}</span>
                    <div className="text-slate-500">Generated {formatDate(rep.created_at)}</div>
                  </div>
                  <Badge variant="outline">{rep.report_type}</Badge>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
