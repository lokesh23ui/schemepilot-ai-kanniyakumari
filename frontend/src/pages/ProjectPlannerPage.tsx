import React, { useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { Link, useNavigate } from "react-router-dom";
import { z } from "zod";
import { ArrowRight, Compass, Play, Sparkles } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { formatINR } from "@/lib/utils";
import type { Project, ProjectAnalysis } from "@/types/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Select, Textarea } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { StatusBadge } from "@/components/common/StatusBadge";

const projectSchema = z.object({
  title: z.string().min(3, "Project title must be at least 3 characters"),
  objective: z.string().min(10, "Describe the development objective in at least 10 characters"),
  location: z.string().min(2, "Location is required"),
  district: z.string().min(2),
  panchayat_or_ulb: z.string().min(2),
  sector: z.string().min(2),
  estimated_budget_inr: z.number().positive("Estimated budget must be greater than 0"),
  beneficiaries: z.string().min(3, "Intended beneficiaries required"),
  timeline_months: z.number().int().min(1).max(120),
});

export function ProjectPlannerPage() {
  const navigate = useNavigate();

  const [title, setTitle] = useState("");
  const [objective, setObjective] = useState("");
  const [location, setLocation] = useState("Agastheeswaram Block, Theroor Village Panchayat");
  const [district, setDistrict] = useState("Kanniyakumari");
  const [jurisdiction, setJurisdiction] = useState("Village Panchayat");
  const [sector, setSector] = useState("Renewable Energy");
  const [budget, setBudget] = useState("1850000");
  const [beneficiaries, setBeneficiaries] = useState("");
  const [componentsText, setComponentsText] = useState("");
  const [timeline, setTimeline] = useState("9");
  const [formError, setFormError] = useState<string | null>(null);

  const { data: existingProjects = [] } = useQuery({
    queryKey: ["projects"],
    queryFn: () => apiFetch<Project[]>("/api/projects"),
  });

  const createMutation = useMutation({
    mutationFn: (payload: Record<string, unknown>) =>
      apiFetch<ProjectAnalysis>("/api/projects", {
        method: "POST",
        body: JSON.stringify(payload),
      }),
    onSuccess: (res) => {
      navigate(`/planner/${res.project.id}/results`);
    },
    onError: (err) => {
      setFormError(err instanceof Error ? err.message : "Failed to analyse project");
    },
  });

  const loadSampleSolarProject = () => {
    setTitle("Solarisation of Public Buildings in a Village Panchayat (Sample)");
    setObjective(
      "I want to solarise all suitable public buildings in a Village Panchayat with a limited government budget, covering Panchayat Bhavan, Primary Health Centre, Anganwadi Centres, Village Library, and Government School."
    );
    setLocation("Agastheeswaram Block, Theroor Village Panchayat");
    setDistrict("Kanniyakumari");
    setJurisdiction("Village Panchayat");
    setSector("Renewable Energy");
    setBudget("1850000");
    setBeneficiaries("3,400 rural residents and 420 school students (Synthetic Demo)");
    setComponentsText("Rooftop Solar PV Systems, LED Lighting Retrofit, Net Metering, Solar Street Lights");
    setTimeline("9");
    setFormError(null);
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setFormError(null);
    const parsed = projectSchema.safeParse({
      title: title.trim(),
      objective: objective.trim(),
      location: location.trim(),
      district: district.trim(),
      panchayat_or_ulb: jurisdiction,
      sector,
      estimated_budget_inr: Number(budget),
      beneficiaries: beneficiaries.trim(),
      timeline_months: Number(timeline),
    });
    if (!parsed.success) {
      setFormError(parsed.error.errors[0]?.message || "Invalid project parameters");
      return;
    }
    const components = componentsText
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);

    createMutation.mutate({
      ...parsed.data,
      components,
    });
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold text-[#0F2942]">
            <Compass className="h-6 w-6 text-[#0D7377]" /> AI Project-to-Scheme Planning Engine
          </h1>
          <p className="text-sm text-slate-600">
            Enter a development objective in natural language. SchemePilot AI orchestrates 8 agents to rank schemes, validate convergence, and build a DPR roadmap.
          </p>
        </div>
        <Button variant="outline" onClick={loadSampleSolarProject}>
          <Sparkles className="h-4 w-4 text-[#0D7377]" /> Fill Village Panchayat Solar Sample
        </Button>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        <Card className="lg:col-span-7">
          <CardHeader>
            <CardTitle>New Project Proposal</CardTitle>
            <CardDescription>All fields are validated and evaluated against live Central & Tamil Nadu scheme rules.</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              {formError && (
                <div className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-700">
                  {formError}
                </div>
              )}

              <div>
                <label className="mb-1 block text-xs font-medium text-slate-700">Project Title</label>
                <Input
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="e.g., Solarisation of Public Buildings in a Village Panchayat"
                />
              </div>

              <div>
                <label className="mb-1 block text-xs font-medium text-slate-700">
                  Development Objective (Natural Language)
                </label>
                <Textarea
                  value={objective}
                  onChange={(e) => setObjective(e.target.value)}
                  placeholder="Describe what public problem you are solving, target buildings/assets, and budget constraints..."
                />
              </div>

              <div className="grid gap-3 sm:grid-cols-2">
                <div>
                  <label className="mb-1 block text-xs font-medium text-slate-700">Location / Habitation</label>
                  <Input value={location} onChange={(e) => setLocation(e.target.value)} />
                </div>
                <div>
                  <label className="mb-1 block text-xs font-medium text-slate-700">District</label>
                  <Input value={district} onChange={(e) => setDistrict(e.target.value)} />
                </div>
              </div>

              <div className="grid gap-3 sm:grid-cols-3">
                <div>
                  <label className="mb-1 block text-xs font-medium text-slate-700">Jurisdiction Type</label>
                  <Select value={jurisdiction} onChange={(e) => setJurisdiction(e.target.value)}>
                    <option value="Village Panchayat">Village Panchayat</option>
                    <option value="Panchayat Union">Panchayat Union</option>
                    <option value="Town Panchayat">Town Panchayat</option>
                    <option value="Municipality">Municipality</option>
                  </Select>
                </div>
                <div>
                  <label className="mb-1 block text-xs font-medium text-slate-700">Project Sector</label>
                  <Select value={sector} onChange={(e) => setSector(e.target.value)}>
                    <option value="Renewable Energy">Renewable Energy</option>
                    <option value="Rural Infrastructure & Governance">Rural Infrastructure & Governance</option>
                    <option value="Drinking Water & Sanitation">Drinking Water & Sanitation</option>
                    <option value="Sanitation & Waste Management">Sanitation & Waste Management</option>
                    <option value="Education & Social Infrastructure">Education & Social Infrastructure</option>
                    <option value="Rural Roads & Connectivity">Rural Roads & Connectivity</option>
                    <option value="Rural Housing">Rural Housing</option>
                  </Select>
                </div>
                <div>
                  <label className="mb-1 block text-xs font-medium text-slate-700">Estimated Budget (INR)</label>
                  <Input type="number" min={10000} value={budget} onChange={(e) => setBudget(e.target.value)} />
                </div>
              </div>

              <div className="grid gap-3 sm:grid-cols-3">
                <div className="sm:col-span-2">
                  <label className="mb-1 block text-xs font-medium text-slate-700">Intended Beneficiaries</label>
                  <Input
                    value={beneficiaries}
                    onChange={(e) => setBeneficiaries(e.target.value)}
                    placeholder="e.g., 3,400 rural residents and 420 school students"
                  />
                </div>
                <div>
                  <label className="mb-1 block text-xs font-medium text-slate-700">Timeline (Months)</label>
                  <Input type="number" min={1} max={60} value={timeline} onChange={(e) => setTimeline(e.target.value)} />
                </div>
              </div>

              <div>
                <label className="mb-1 block text-xs font-medium text-slate-700">
                  Project Components (comma-separated)
                </label>
                <Input
                  value={componentsText}
                  onChange={(e) => setComponentsText(e.target.value)}
                  placeholder="Rooftop Solar PV, LED Lighting, Net Metering"
                />
              </div>

              <Button type="submit" variant="teal" size="lg" className="w-full" disabled={createMutation.isPending}>
                <Play className="h-4 w-4" />
                {createMutation.isPending ? "Running 8-Agent AI Orchestration..." : "Run AI Scheme Matching & Convergence"}
              </Button>
            </form>
          </CardContent>
        </Card>

        {/* Existing & Preloaded Demo Projects */}
        <Card className="lg:col-span-5">
          <CardHeader>
            <CardTitle>Saved & Preloaded Demo Projects</CardTitle>
            <CardDescription>Open any project to view scheme rankings, convergence & roadmap</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {existingProjects.map((p) => (
              <div key={p.id} className="rounded-lg border border-slate-200 p-3.5">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <StatusBadge status={p.status} />
                    {p.is_demo && <Badge variant="teal">Preloaded Demo</Badge>}
                  </div>
                  <span className="text-xs font-semibold text-[#0F2942]">{formatINR(p.estimated_budget_inr)}</span>
                </div>
                <h3 className="mt-2 text-sm font-bold text-[#0F2942]">{p.title}</h3>
                <p className="mt-1 line-clamp-2 text-xs text-slate-600">{p.objective}</p>
                <div className="mt-3 flex flex-wrap gap-2">
                  <Link to={`/planner/${p.id}/results`}>
                    <Button size="sm" variant="default">
                      Recommendations <ArrowRight className="h-3.5 w-3.5" />
                    </Button>
                  </Link>
                  <Link to={`/funding/${p.id}`}>
                    <Button size="sm" variant="outline">Funding</Button>
                  </Link>
                  <Link to={`/roadmaps/${p.id}`}>
                    <Button size="sm" variant="outline">Roadmap</Button>
                  </Link>
                </div>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
