import React, { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { ExternalLink, Search, Sparkles } from "lucide-react";
import { apiFetch } from "@/lib/api";
import type { SchemeExplorerResponse } from "@/types/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input, Select } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { StatusBadge } from "@/components/common/StatusBadge";

const EXAMPLE_QUERIES = [
  "Find schemes supporting rural infrastructure development.",
  "Show government schemes for renewable energy projects.",
  "Find funding opportunities for Village Panchayat development.",
  "Which schemes support drinking water infrastructure?",
  "Show schemes available to eligible rural beneficiaries.",
];

export function SchemeExplorerPage() {
  const [query, setQuery] = useState(EXAMPLE_QUERIES[1]);
  const [level, setLevel] = useState("");

  const exploreMutation = useMutation({
    mutationFn: (payload: { query: string; government_level?: string }) =>
      apiFetch<SchemeExplorerResponse>("/api/schemes/explore", {
        method: "POST",
        body: JSON.stringify(payload),
      }),
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    exploreMutation.mutate({
      query: query.trim(),
      government_level: level || undefined,
    });
  };

  const result = exploreMutation.data;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="flex items-center gap-2 text-2xl font-bold text-[#0F2942]">
          <Sparkles className="h-6 w-6 text-[#0D7377]" /> AI Scheme Explorer (RAG Search)
        </h1>
        <p className="text-sm text-slate-600">
          Ask natural-language policy questions. Responses are grounded strictly in indexed official scheme guidelines and source citations.
        </p>
      </div>

      <Card>
        <CardContent className="p-5">
          <form onSubmit={handleSubmit} className="flex flex-col gap-3 md:flex-row">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
              <Input
                className="pl-9"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Ask a natural-language question about Central or Tamil Nadu schemes..."
              />
            </div>
            <Select className="md:w-52" value={level} onChange={(e) => setLevel(e.target.value)}>
              <option value="">Central & Tamil Nadu</option>
              <option value="Central">Central Only</option>
              <option value="Tamil Nadu">Tamil Nadu Only</option>
            </Select>
            <Button type="submit" variant="teal" disabled={exploreMutation.isPending}>
              {exploreMutation.isPending ? "Searching Guidelines..." : "Search with AI RAG"}
            </Button>
          </form>

          <div className="mt-4 flex flex-wrap items-center gap-2">
            <span className="text-xs font-medium text-slate-500">Try example queries:</span>
            {EXAMPLE_QUERIES.map((eq) => (
              <button
                key={eq}
                type="button"
                onClick={() => {
                  setQuery(eq);
                  exploreMutation.mutate({ query: eq, government_level: level || undefined });
                }}
                className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs text-slate-700 hover:border-[#0D7377] hover:bg-teal-50 cursor-pointer"
              >
                {eq}
              </button>
            ))}
          </div>
        </CardContent>
      </Card>

      {exploreMutation.isError && (
        <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          {exploreMutation.error instanceof Error ? exploreMutation.error.message : "Search failed"}
        </div>
      )}

      {result && (
        <div className="space-y-6">
          <Card className="border-teal-200 bg-teal-50/40">
            <CardHeader>
              <div className="flex flex-wrap items-center justify-between gap-2">
                <CardTitle>Grounded Discovery Synthesis</CardTitle>
                <Badge variant="teal">
                  Mode: {result.mode === "gemini_rag" ? "Gemini RAG" : "Deterministic Hybrid RAG"}
                </Badge>
              </div>
            </CardHeader>
            <CardContent className="space-y-3 text-sm text-slate-800">
              <p className="leading-relaxed">{result.answer_summary}</p>
            </CardContent>
          </Card>

          <div className="grid gap-6 lg:grid-cols-12">
            <div className="space-y-3 lg:col-span-7">
              <h2 className="text-base font-bold text-[#0F2942]">
                Matched Schemes ({result.matched_schemes.length})
              </h2>
              {result.matched_schemes.map((s) => (
                <Card key={s.id}>
                  <CardContent className="p-4">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex items-center gap-2">
                        <Badge variant={s.government_level === "Central" ? "default" : "teal"}>
                          {s.government_level}
                        </Badge>
                        <StatusBadge status={s.status} />
                      </div>
                      <Link to={`/schemes/${s.id}`} className="text-xs font-semibold text-[#0D7377] hover:underline">
                        Open Scheme Detail →
                      </Link>
                    </div>
                    <h3 className="mt-2 text-sm font-bold text-[#0F2942]">{s.name}</h3>
                    <p className="mt-1 text-xs text-slate-600">{s.objective}</p>
                  </CardContent>
                </Card>
              ))}
            </div>

            <div className="space-y-3 lg:col-span-5">
              <h2 className="text-base font-bold text-[#0F2942]">
                Retrieved Guideline Citations ({result.citations.length})
              </h2>
              {result.citations.map((c, idx) => (
                <Card key={`${c.section_ref}-${idx}`}>
                  <CardContent className="p-4 text-xs">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-semibold text-[#0F2942]">{c.scheme_name}</span>
                      <Badge variant="outline">Match {(c.score * 100).toFixed(0)}%</Badge>
                    </div>
                    <div className="mt-0.5 font-medium text-[#0D7377]">{c.section_ref}</div>
                    <p className="mt-1.5 leading-relaxed text-slate-600">{c.excerpt}</p>
                    <a
                      href={c.source_url}
                      target="_blank"
                      rel="noreferrer"
                      className="mt-2 inline-flex items-center gap-1 text-[11px] font-medium text-slate-500 hover:text-[#0F2942]"
                    >
                      {c.source_url} <ExternalLink className="h-3 w-3" />
                    </a>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
