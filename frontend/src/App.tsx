import React from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";
import { AppShell } from "@/components/layout/AppShell";
import { LandingPage } from "@/pages/LandingPage";
import { LoginPage } from "@/pages/LoginPage";
import { DashboardPage } from "@/pages/DashboardPage";
import { SchemeUniversePage } from "@/pages/SchemeUniversePage";
import { SchemeDetailPage } from "@/pages/SchemeDetailPage";
import { SchemeComparePage } from "@/pages/SchemeComparePage";
import { SchemeExplorerPage } from "@/pages/SchemeExplorerPage";
import { ProjectPlannerPage } from "@/pages/ProjectPlannerPage";
import { RecommendationResultsPage } from "@/pages/RecommendationResultsPage";
import { FundingAnalysisPage } from "@/pages/FundingAnalysisPage";
import { ComplianceWorkspacePage } from "@/pages/ComplianceWorkspacePage";
import { DocumentLibraryPage } from "@/pages/DocumentLibraryPage";
import { RoadmapsPage } from "@/pages/RoadmapsPage";
import { ReportsPage } from "@/pages/ReportsPage";
import { AdminDashboardPage } from "@/pages/AdminDashboardPage";
import { SchemeVerificationPage } from "@/pages/SchemeVerificationPage";
import { SettingsPage } from "@/pages/SettingsPage";

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-sm text-slate-600">
        Verifying SchemePilot AI session...
      </div>
    );
  }
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
}

export function App() {
  return (
    <Routes>
      {/* Public Routes */}
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={<LoginPage />} />

      {/* Authenticated Enterprise Workspace Routes */}
      <Route
        element={
          <ProtectedRoute>
            <AppShell />
          </ProtectedRoute>
        }
      >
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/schemes" element={<SchemeUniversePage />} />
        <Route path="/schemes/compare" element={<SchemeComparePage />} />
        <Route path="/schemes/:id" element={<SchemeDetailPage />} />
        <Route path="/explorer" element={<SchemeExplorerPage />} />
        <Route path="/planner" element={<ProjectPlannerPage />} />
        <Route path="/planner/:projectId/results" element={<RecommendationResultsPage />} />
        <Route path="/funding" element={<FundingAnalysisPage />} />
        <Route path="/funding/:projectId" element={<FundingAnalysisPage />} />
        <Route path="/compliance" element={<ComplianceWorkspacePage />} />
        <Route path="/documents" element={<DocumentLibraryPage />} />
        <Route path="/roadmaps" element={<RoadmapsPage />} />
        <Route path="/roadmaps/:projectId" element={<RoadmapsPage />} />
        <Route path="/reports" element={<ReportsPage />} />
        <Route path="/admin" element={<AdminDashboardPage />} />
        <Route path="/admin/verifications" element={<SchemeVerificationPage />} />
        <Route path="/settings" element={<SettingsPage />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default App;
