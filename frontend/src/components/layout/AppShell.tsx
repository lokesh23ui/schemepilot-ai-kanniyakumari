import React, { useState } from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  BookOpen,
  Compass,
  FileCheck2,
  FileText,
  FolderOpen,
  GitBranch,
  HelpCircle,
  Landmark,
  LayoutDashboard,
  LogOut,
  Menu,
  Scale,
  Settings,
  ShieldCheck,
  Sparkles,
  UserCheck,
  Wallet,
  X,
} from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import { BackendStatusPill } from "@/components/common/BackendStatusPill";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

const TOUR_STEPS = [
  {
    title: "1. Explore Verified Scheme Universe",
    desc: "Browse 19 verified Central and Tamil Nadu schemes with original official URLs, eligibility rules, and funding ceilings.",
    route: "/schemes",
  },
  {
    title: "2. Natural-Language AI Scheme Explorer",
    desc: "Ask natural-language policy questions and inspect cited RAG guideline chunks.",
    route: "/explorer",
  },
  {
    title: "3. Project-to-Scheme Planning Engine",
    desc: "Run the preloaded 'Solarisation of Public Buildings in a Village Panchayat' project and inspect the 6-stage Agent Activity Timeline.",
    route: "/planner",
  },
  {
    title: "4. Funding & Convergence Intelligence",
    desc: "Compare Central, State, and Community contributions and verify anti-duplication convergence rules.",
    route: "/funding",
  },
  {
    title: "5. Eligibility & Compliance Workspace",
    desc: "Upload a supporting PDF (e.g., Gram Sabha resolution) and generate Pass/Fail/Needs Verification audits with guideline citations.",
    route: "/compliance",
  },
  {
    title: "6. 9-Step DPR & Implementation Roadmap + PDF Export",
    desc: "Track approvals from Concept Preparation to Progress Monitoring and export a print-ready Government PDF report.",
    route: "/roadmaps",
  },
];

export function AppShell() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [tourOpen, setTourOpen] = useState(false);

  const isAdmin = user?.role?.name === "admin";

  const primaryNav = [
    { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
    { to: "/schemes", label: "Scheme Universe", icon: BookOpen },
    { to: "/explorer", label: "AI Scheme Explorer", icon: Sparkles },
    { to: "/schemes/compare", label: "Compare Schemes", icon: Scale },
    { to: "/planner", label: "Project Planner", icon: Compass },
    { to: "/funding", label: "Funding Intelligence", icon: Wallet },
    { to: "/compliance", label: "Compliance", icon: FileCheck2 },
    { to: "/documents", label: "Document Library", icon: FolderOpen },
    { to: "/roadmaps", label: "Roadmaps", icon: GitBranch },
    { to: "/reports", label: "Reports", icon: FileText },
  ];

  const adminNav = isAdmin
    ? [
        { to: "/admin", label: "Administration", icon: ShieldCheck },
        { to: "/admin/verifications", label: "Scheme Verifications", icon: UserCheck },
      ]
    : [];

  const handleLogout = () => {
    logout();
    navigate("/");
  };

  const renderLinks = () => (
    <div className="flex flex-1 flex-col justify-between overflow-y-auto px-3 py-4">
      <div className="space-y-6">
        <div>
          <p className="mb-2 px-3 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
            Decision Support
          </p>
          <nav className="space-y-1">
            {primaryNav.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.to === "/schemes" || item.to === "/admin"}
                  onClick={() => setMobileOpen(false)}
                  className={({ isActive }) =>
                    cn(
                      "flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
                      isActive
                        ? "bg-[#0F2942] text-white"
                        : "text-slate-700 hover:bg-slate-100 hover:text-[#0F2942]"
                    )
                  }
                >
                  <Icon className="h-4 w-4 shrink-0" />
                  <span>{item.label}</span>
                </NavLink>
              );
            })}
          </nav>
        </div>

        {adminNav.length > 0 && (
          <div>
            <p className="mb-2 px-3 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
              Governance & Admin
            </p>
            <nav className="space-y-1">
              {adminNav.map((item) => {
                const Icon = item.icon;
                return (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    end={item.to === "/admin"}
                    onClick={() => setMobileOpen(false)}
                    className={({ isActive }) =>
                      cn(
                        "flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
                        isActive
                          ? "bg-[#0F2942] text-white"
                          : "text-slate-700 hover:bg-slate-100 hover:text-[#0F2942]"
                      )
                    }
                  >
                    <Icon className="h-4 w-4 shrink-0" />
                    <span>{item.label}</span>
                  </NavLink>
                );
              })}
            </nav>
          </div>
        )}
      </div>

      <div className="mt-6 space-y-2 border-t border-slate-200 pt-4">
        <NavLink
          to="/settings"
          onClick={() => setMobileOpen(false)}
          className={({ isActive }) =>
            cn(
              "flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
              isActive ? "bg-[#0F2942] text-white" : "text-slate-700 hover:bg-slate-100"
            )
          }
        >
          <Settings className="h-4 w-4 shrink-0" />
          <span>Profile & Settings</span>
        </NavLink>
        <button
          type="button"
          onClick={handleLogout}
          className="flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-sm font-medium text-red-600 hover:bg-red-50 cursor-pointer"
        >
          <LogOut className="h-4 w-4 shrink-0" />
          <span>Sign Out</span>
        </button>
      </div>
    </div>
  );

  return (
    <div className="flex min-h-screen bg-slate-50">
      {/* Desktop Sidebar */}
      <aside className="hidden w-64 shrink-0 flex-col border-r border-slate-200 bg-white lg:flex">
        <Link to="/dashboard" className="flex items-center gap-2.5 border-b border-slate-200 px-5 py-4">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-[#0F2942] text-white">
            <Landmark className="h-5 w-5" />
          </div>
          <div>
            <div className="text-sm font-bold tracking-tight text-[#0F2942]">SchemePilot AI</div>
            <div className="text-[11px] font-medium text-[#0D7377]">KKH-26 Decision Support</div>
          </div>
        </Link>
        {renderLinks()}
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div className="fixed inset-0 bg-slate-900/40" onClick={() => setMobileOpen(false)} />
          <aside className="relative flex w-72 max-w-[85vw] flex-col bg-white shadow-xl">
            <div className="flex items-center justify-between border-b border-slate-200 px-4 py-3.5">
              <div className="flex items-center gap-2">
                <Landmark className="h-5 w-5 text-[#0F2942]" />
                <span className="font-bold text-[#0F2942]">SchemePilot AI</span>
              </div>
              <button type="button" onClick={() => setMobileOpen(false)} className="p-1 text-slate-500">
                <X className="h-5 w-5" />
              </button>
            </div>
            {renderLinks()}
          </aside>
        </div>
      )}

      {/* Main Column */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex h-14 items-center justify-between border-b border-slate-200 bg-white px-4 lg:px-6">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              className="rounded-lg p-1.5 text-slate-600 hover:bg-slate-100 lg:hidden"
              aria-label="Open navigation"
            >
              <Menu className="h-5 w-5" />
            </button>
            <span className="hidden text-xs font-medium text-slate-500 sm:inline">
              Tamil Nadu & Central Schemes • Kanniyakumari District Planning Workspace
            </span>
          </div>

          <div className="flex items-center gap-3">
            <BackendStatusPill className="hidden md:inline-flex" />
            <Button variant="outline" size="sm" onClick={() => setTourOpen(true)}>
              <HelpCircle className="h-4 w-4 text-[#0D7377]" />
              <span className="hidden sm:inline">Evaluator Guided Tour</span>
            </Button>
            {user && (
              <div className="flex items-center gap-2 rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1">
                <div className="hidden text-right sm:block">
                  <div className="text-xs font-semibold text-[#0F2942]">{user.full_name}</div>
                  <div className="text-[11px] text-slate-500">{user.designation}</div>
                </div>
                <Badge variant="teal" className="uppercase">
                  {user.role?.name}
                </Badge>
              </div>
            )}
          </div>
        </header>

        <main className="flex-1 p-4 md:p-6 lg:p-8">
          <Outlet />
        </main>
      </div>

      {/* Guided Evaluator Tour Modal */}
      {tourOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
          <div className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-xl border border-slate-200 bg-white p-6 shadow-xl">
            <div className="flex items-start justify-between gap-4 border-b border-slate-200 pb-4">
              <div>
                <Badge variant="teal" className="mb-1">KKH-26 Judge & Evaluator Guide</Badge>
                <h2 className="text-lg font-bold text-[#0F2942]">
                  End-to-End Demo: Village Panchayat Public Building Solarisation
                </h2>
                <p className="text-sm text-slate-600">
                  Follow these 6 interactive steps to evaluate SchemePilot AI from development intent to PDF DPR export.
                </p>
              </div>
              <button
                type="button"
                onClick={() => setTourOpen(false)}
                className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-600 cursor-pointer"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="my-4 space-y-3">
              {TOUR_STEPS.map((step) => (
                <div
                  key={step.title}
                  className="flex flex-col justify-between gap-3 rounded-lg border border-slate-200 bg-slate-50 p-3.5 sm:flex-row sm:items-center"
                >
                  <div>
                    <div className="text-sm font-semibold text-[#0F2942]">{step.title}</div>
                    <p className="text-xs text-slate-600">{step.desc}</p>
                  </div>
                  <Button
                    size="sm"
                    variant="teal"
                    onClick={() => {
                      setTourOpen(false);
                      navigate(step.route);
                    }}
                  >
                    Open
                  </Button>
                </div>
              ))}
            </div>

            <div className="flex justify-end border-t border-slate-200 pt-3">
              <Button variant="outline" onClick={() => setTourOpen(false)}>
                Close Guide
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
