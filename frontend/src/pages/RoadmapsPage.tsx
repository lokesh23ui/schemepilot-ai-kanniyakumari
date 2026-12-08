import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useParams } from "react-router-dom";
import { Download, GitBranch, RefreshCw } from "lucide-react";
import { apiFetch, downloadPdf } from "@/lib/api";
import type { ImplementationRoadmap, Project } from "@/types/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Select } from "@/components/ui/input";
import { StatusBadge } from "@/components/common/StatusBadge";

export function RoadmapsPage() {
  const { projectId: routeProjectId } = useParams<{ projectId?: string }>();
  const queryClient = useQueryClient();
  const [selectedId, setSelectedId] = useState(routeProjectId || "");
  const [exporting, setExporting] = useState(false);

  const { data: projects = [] } = useQuery({
    queryKey: ["projects"],
    queryFn: () => apiFetch<Project[]>("/api/projects"),
  });

  const activeProjectId = selectedId || routeProjectId || projects[0]?.id || "";

  const { data: roadmap, isLoading } = useQuery({
    queryKey: ["roadmap", activeProjectId],
    queryFn: () => apiFetch<ImplementationRoadmap>(`/api/roadmaps/${activeProjectId}`),
    enabled: Boolean(activeProjectId),
  });

  const regenMutation = useMutation({
    mutationFn: () =>
      apiFetch<ImplementationRoadmap>(`/api/roadmaps/${activeProjectId}/generate`, {
        method: "POST",
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["roadmap", activeProjectId] });
    },
  });

  const statusMutation = useMutation({
    mutationFn: ({ taskId, status }: { taskId: string; status: string }) =>
      apiFetch(`/api/roadmaps/tasks/${taskId}`, {
        method: "PATCH",
        body: JSON.stringify({ status }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["roadmap", activeProjectId] });
      queryClient.invalidateQueries({ queryKey: ["dashboard-analytics"] });
    },
  });

  const handleExportPdf = async () => {
    if (!activeProjectId) return;
    setExporting(true);
    try {
      await downloadPdf(`/api/roadmaps/${activeProjectId}/export/pdf`, `SchemePilot_Roadmap_${activeProjectId.slice(0, 8)}.pdf`);
      queryClient.invalidateQueries({ queryKey: ["reports"] });
    } finally {
      setExporting(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold text-[#0F2942]">
            <GitBranch className="h-6 w-6 text-[#0D7377]" /> DPR & Implementation Roadmap Assistant
          </h1>
          <p className="text-sm text-slate-600">
            9-stage departmental execution pathway with dependencies, responsible authorities, and PDF report export.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="w-64">
            <Select value={activeProjectId} onChange={(e) => setSelectedId(e.target.value)}>
              {projects.map((p) => (
                <option key={p.id} value={p.id}>{p.title}</option>
              ))}
            </Select>
          </div>
          <Button variant="outline" size="sm" onClick={() => regenMutation.mutate()} disabled={!activeProjectId || regenMutation.isPending}>
            <RefreshCw className={`h-4 w-4 ${regenMutation.isPending ? "animate-spin" : ""}`} /> Regenerate
          </Button>
          <Button variant="teal" size="sm" onClick={handleExportPdf} disabled={!activeProjectId || exporting}>
            <Download className="h-4 w-4" /> {exporting ? "Exporting PDF..." : "Export PDF Report"}
          </Button>
        </div>
      </div>

      {isLoading || !roadmap ? (
        <div className="py-12 text-center text-sm text-slate-500">Loading implementation roadmap...</div>
      ) : (
        <>
          <Card className="border-teal-200 bg-teal-50/40">
            <CardHeader>
              <CardTitle>{roadmap.title}</CardTitle>
              <CardDescription>{roadmap.summary}</CardDescription>
            </CardHeader>
          </Card>

          <div className="space-y-4">
            {roadmap.tasks.map((task) => (
              <Card key={task.id}>
                <CardContent className="p-5">
                  <div className="flex flex-wrap items-start justify-between gap-4">
                    <div className="flex items-start gap-3">
                      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-[#0F2942] text-xs font-bold text-white">
                        {task.step_number}
                      </div>
                      <div>
                        <div className="flex flex-wrap items-center gap-2">
                          <h3 className="text-base font-bold text-[#0F2942]">{task.phase_name}</h3>
                          <StatusBadge status={task.status} />
                        </div>
                        <p className="mt-1 text-sm text-slate-700">{task.required_action}</p>
                      </div>
                    </div>

                    <div className="w-40">
                      <Select
                        value={task.status}
                        onChange={(e) => statusMutation.mutate({ taskId: task.id, status: e.target.value })}
                      >
                        <option value="Pending">Pending</option>
                        <option value="In Progress">In Progress</option>
                        <option value="Completed">Completed</option>
                        <option value="Blocked">Blocked</option>
                      </Select>
                    </div>
                  </div>

                  <div className="mt-4 grid gap-3 border-t border-slate-100 pt-3 text-xs md:grid-cols-3">
                    <div>
                      <span className="font-semibold text-slate-500">Responsible Authority</span>
                      <p className="mt-0.5 font-medium text-[#0F2942]">{task.responsible_authority}</p>
                    </div>
                    <div>
                      <span className="font-semibold text-slate-500">Required Documents</span>
                      <ul className="mt-0.5 list-inside list-disc text-slate-700">
                        {task.required_documents.map((d) => <li key={d}>{d}</li>)}
                      </ul>
                    </div>
                    <div>
                      <span className="font-semibold text-slate-500">Dependencies & Pending Items</span>
                      <p className="mt-0.5 text-slate-600">
                        {task.dependencies.length > 0 ? `Depends on: ${task.dependencies.join(", ")}` : "Initial step"}
                      </p>
                      {task.pending_requirements.length > 0 && (
                        <p className="mt-0.5 font-medium text-amber-800">
                          Pending: {task.pending_requirements.join("; ")}
                        </p>
                      )}
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
