import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  ArrowRight,
  BookOpen,
  CheckCircle2,
  Compass,
  FileCheck2,
  GitBranch,
  Landmark,
  ShieldCheck,
  Sparkles,
  Wallet,
} from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import { getApiConfigError } from "@/lib/api";
import { BackendStatusPill } from "@/components/common/BackendStatusPill";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";

export function LandingPage() {
  const { demoLogin, user } = useAuth();
  const navigate = useNavigate();
  const [loadingRole, setLoadingRole] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const configError = getApiConfigError();

  const handleDemo = async (role: "officer" | "admin" | "evaluator") => {
    setLoadingRole(role);
    setError(null);
    try {
      await demoLogin(role);
      navigate("/dashboard");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Demo login failed");
    } finally {
      setLoadingRole(null);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      {/* Top Bar */}
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-[#0F2942] text-white">
              <Landmark className="h-5 w-5" />
            </div>
            <div>
              <span className="text-base font-bold text-[#0F2942]">SchemePilot AI</span>
              <span className="ml-2 hidden rounded bg-teal-50 px-2 py-0.5 text-xs font-medium text-[#0D7377] sm:inline">
                KKH-26 • GovTech Decision Support
              </span>
            </div>
          </div>
          <div className="flex shrink-0 items-center gap-2 sm:gap-3">
            {user ? (
              <Button variant="teal" size="sm" onClick={() => navigate("/dashboard")}>
                Workspace <ArrowRight className="h-4 w-4" />
              </Button>
            ) : (
              <>
                <Link to="/login" className="whitespace-nowrap text-xs font-medium text-slate-700 hover:text-[#0F2942] sm:text-sm">
                  Sign In
                </Link>
                <Button
                  variant="teal"
                  size="sm"
                  className="whitespace-nowrap"
                  onClick={() => handleDemo("officer")}
                  disabled={loadingRole !== null}
                >
                  {loadingRole === "officer" ? (
                    "Signing in..."
                  ) : (
                    <>
                      <span className="sm:hidden">Demo</span>
                      <span className="hidden sm:inline">Launch Demo Workspace</span>
                    </>
                  )}
                </Button>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="border-b border-slate-200 bg-white">
        <div className="mx-auto grid max-w-7xl gap-10 px-4 py-14 sm:px-6 lg:grid-cols-12 lg:items-center lg:px-8 lg:py-20">
          <div className="lg:col-span-7">
            <Badge variant="teal" className="mb-4">
              Kanniyakumari Hackathon • Problem Statement KKH-26
            </Badge>
            <h1 className="text-3xl font-bold tracking-tight text-[#0F2942] sm:text-4xl lg:text-5xl">
              From Development Intent to Verified Government Funding.
            </h1>
            <p className="mt-4 max-w-2xl text-base leading-relaxed text-slate-600 sm:text-lg">
              SchemePilot AI is an enterprise decision-support platform for District and Block Development Officers.
              Discover verified Central and Tamil Nadu schemes, evaluate multi-scheme convergence without
              duplicate billing, audit DPR compliance against official guidelines, and generate 9-stage
              implementation roadmaps.
            </p>

            {error && (
              <div className="mt-4 rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-sm text-red-700">
                {error}
              </div>
            )}
            {!error && configError && (
              <div className="mt-4 rounded-lg border border-amber-300 bg-amber-50 px-4 py-2 text-sm text-amber-900">
                {configError}
              </div>
            )}

            <div className="mt-7 flex flex-wrap items-center gap-3">
              <Button
                size="lg"
                variant="default"
                onClick={() => handleDemo("officer")}
                disabled={loadingRole !== null}
              >
                {loadingRole === "officer" ? "Starting Officer Demo..." : "Demo Login: Development Officer"}
                <ArrowRight className="h-4 w-4" />
              </Button>
              <Button
                size="lg"
                variant="teal"
                onClick={() => handleDemo("admin")}
                disabled={loadingRole !== null}
              >
                {loadingRole === "admin" ? "Starting Admin Demo..." : "Demo Login: Administrator"}
              </Button>
              <Button
                size="lg"
                variant="outline"
                onClick={() => handleDemo("evaluator")}
                disabled={loadingRole !== null}
              >
                {loadingRole === "evaluator" ? "Opening..." : "Read-Only Evaluator Mode"}
              </Button>
            </div>

            <div className="mt-6 flex flex-wrap items-center gap-x-5 gap-y-2 text-xs font-medium text-slate-500">
              <BackendStatusPill />
              <span className="flex items-center gap-1.5">
                <CheckCircle2 className="h-4 w-4 text-[#0D7377]" /> 19 Verified Central & TN Schemes
              </span>
              <span className="flex items-center gap-1.5">
                <CheckCircle2 className="h-4 w-4 text-[#0D7377]" /> Source-Cited RAG Compliance
              </span>
              <span className="flex items-center gap-1.5">
                <CheckCircle2 className="h-4 w-4 text-[#0D7377]" /> Preloaded Village Panchayat Solar Demo
              </span>
            </div>
          </div>

          {/* Structured Workflow Preview Card */}
          <div className="lg:col-span-5">
            <Card className="border-slate-200 bg-slate-50/70">
              <CardContent className="p-6">
                <div className="mb-3 flex items-center justify-between">
                  <span className="text-xs font-semibold uppercase tracking-wider text-[#0D7377]">
                    Preloaded End-to-End Demo Case
                  </span>
                  <Badge variant="outline">Synthetic Demo</Badge>
                </div>
                <h2 className="text-lg font-bold text-[#0F2942]">
                  Solarisation of Public Buildings in a Village Panchayat
                </h2>
                <p className="mt-1.5 text-sm text-slate-600">
                  Theroor Village Panchayat, Kanniyakumari • Budget: ₹18,50,000 • 22 kWp Rooftop Solar & LEDs
                </p>

                <div className="mt-5 space-y-2.5 text-xs">
                  <div className="flex items-center justify-between rounded-lg border border-slate-200 bg-white px-3 py-2">
                    <span className="font-medium text-slate-800">15th FC Untied Grants (XV-FC)</span>
                    <Badge variant="success">Eligible • ₹7.4L</Badge>
                  </div>
                  <div className="flex items-center justify-between rounded-lg border border-slate-200 bg-white px-3 py-2">
                    <span className="font-medium text-slate-800">Namakku Naame Thittam (NNT)</span>
                    <Badge variant="success">Eligible • ₹5.55L</Badge>
                  </div>
                  <div className="flex items-center justify-between rounded-lg border border-slate-200 bg-white px-3 py-2">
                    <span className="font-medium text-slate-800">MPLADS (Non-Conventional Energy)</span>
                    <Badge variant="success">Eligible • ₹2.78L</Badge>
                  </div>
                  <div className="flex items-center justify-between rounded-lg border border-red-200 bg-red-50/50 px-3 py-2">
                    <span className="font-medium text-slate-800">PM Surya Ghar (Residential CFA)</span>
                    <Badge variant="danger">Flagged Ineligible</Badge>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </section>

      {/* Core Platform Capabilities */}
      <section className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
        <div className="mb-8">
          <h2 className="text-xl font-bold text-[#0F2942]">Integrated GovTech Modules</h2>
          <p className="text-sm text-slate-600">
            Designed exclusively for public administration planning, compliance verification, and audit traceability.
          </p>
        </div>
        <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {[
            {
              icon: BookOpen,
              title: "Scheme Universe & Comparison",
              desc: "Searchable directory of Central and Tamil Nadu schemes with original official URLs, eligibility rules, and 3-way side-by-side comparison.",
            },
            {
              icon: Sparkles,
              title: "RAG AI Scheme Explorer",
              desc: "Natural-language search grounded in official guideline chunks with explicit citations and zero hallucinated provisions.",
            },
            {
              icon: Compass,
              title: "Project-to-Scheme Engine",
              desc: "Multi-agent scoring across Sector, Jurisdiction, Components, and Financial Fit with an observable 6-stage Agent Activity Timeline.",
            },
            {
              icon: Wallet,
              title: "Funding & Convergence Intelligence",
              desc: "Central/State/Local contribution breakdown and documented anti-duplication guardrails before combining scheme funds.",
            },
            {
              icon: FileCheck2,
              title: "Eligibility & Compliance Engine",
              desc: "Upload supporting PDFs, extract text automatically, and audit requirements as Pass, Fail, or Needs Verification.",
            },
            {
              icon: GitBranch,
              title: "DPR & 9-Step Roadmap + PDF Export",
              desc: "Departmental action steps from Concept Preparation to Progress Monitoring with one-click ReportLab PDF export.",
            },
          ].map((item) => {
            const Icon = item.icon;
            return (
              <Card key={item.title} className="border-slate-200">
                <CardContent className="p-5">
                  <div className="mb-3 flex h-9 w-9 items-center justify-center rounded-lg bg-teal-50 text-[#0D7377]">
                    <Icon className="h-5 w-5" />
                  </div>
                  <h3 className="text-sm font-semibold text-[#0F2942]">{item.title}</h3>
                  <p className="mt-1.5 text-xs leading-relaxed text-slate-600">{item.desc}</p>
                </CardContent>
              </Card>
            );
          })}
        </div>
      </section>

      <footer className="border-t border-slate-200 bg-white py-6 text-center text-xs text-slate-500">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 sm:px-6 lg:px-8">
          <span className="flex items-center gap-1.5">
            <ShieldCheck className="h-4 w-4 text-[#0D7377]" /> SchemePilot AI — KKH-26 Software & AI Track
          </span>
          <span>Advisory Decision Support • Final administrative sanction rests with competent Government authorities.</span>
        </div>
      </footer>
    </div>
  );
}
