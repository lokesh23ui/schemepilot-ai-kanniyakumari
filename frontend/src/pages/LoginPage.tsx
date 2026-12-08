import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Landmark, ShieldCheck } from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import { getApiConfigError } from "@/lib/api";
import { BackendStatusPill } from "@/components/common/BackendStatusPill";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

export function LoginPage() {
  const { login, demoLogin } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("officer@schemepilot.gov.in");
  const [password, setPassword] = useState("SchemePilot@2026");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const configError = getApiConfigError();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      await login(email, password);
      navigate("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed");
    } finally {
      setSubmitting(false);
    }
  };

  const handleDemo = async (role: "officer" | "admin" | "evaluator") => {
    setSubmitting(true);
    setError(null);
    try {
      await demoLogin(role);
      navigate("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Demo access failed");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-slate-50 px-4 py-10">
      <Link to="/" className="mb-4 flex items-center gap-2.5">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-[#0F2942] text-white">
          <Landmark className="h-5 w-5" />
        </div>
        <div>
          <div className="text-lg font-bold text-[#0F2942]">SchemePilot AI</div>
          <div className="text-xs text-[#0D7377]">Government Schemes Planning & Decision Support</div>
        </div>
      </Link>

      <div className="mb-5">
        <BackendStatusPill />
      </div>

      {configError && (
        <div className="mb-5 w-full max-w-3xl rounded-lg border border-amber-300 bg-amber-50 px-4 py-2.5 text-xs text-amber-900">
          {configError}
        </div>
      )}

      <div className="grid w-full max-w-3xl gap-6 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Officer & Admin Sign In</CardTitle>
            <CardDescription>Access SchemePilot AI using your registered credentials.</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              {error && (
                <div className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-700">
                  {error}
                </div>
              )}
              <div>
                <label className="mb-1 block text-xs font-medium text-slate-700">Official Email</label>
                <Input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="officer@schemepilot.gov.in"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-medium text-slate-700">Password</label>
                <Input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
              </div>
              <Button type="submit" className="w-full" disabled={submitting}>
                {submitting ? "Signing in..." : "Sign In"}
              </Button>
            </form>
          </CardContent>
        </Card>

        <Card className="border-teal-200 bg-teal-50/40">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <ShieldCheck className="h-5 w-5 text-[#0D7377]" /> Instant Demo Access
            </CardTitle>
            <CardDescription>
              No account creation required for hackathon judges and evaluators. Synthetic demo profiles only.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            <Button
              variant="default"
              className="w-full justify-between"
              onClick={() => handleDemo("officer")}
              disabled={submitting}
            >
              <span>1. Block Development Officer</span>
              <span className="text-xs opacity-80">Full Planning</span>
            </Button>
            <Button
              variant="teal"
              className="w-full justify-between"
              onClick={() => handleDemo("admin")}
              disabled={submitting}
            >
              <span>2. District Administrator</span>
              <span className="text-xs opacity-80">Verify & Audit</span>
            </Button>
            <Button
              variant="outline"
              className="w-full justify-between"
              onClick={() => handleDemo("evaluator")}
              disabled={submitting}
            >
              <span>3. Hackathon Evaluator</span>
              <span className="text-xs text-slate-500">Read-Only</span>
            </Button>
            <p className="pt-2 text-[11px] leading-relaxed text-slate-600">
              Demo credentials: <code>officer@schemepilot.gov.in</code> / <code>SchemePilot@2026</code> or{" "}
              <code>admin@schemepilot.gov.in</code> / <code>AdminPilot@2026</code>.
            </p>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
