import { useQuery } from "@tanstack/react-query";
import { AlertTriangle, CheckCircle2, Loader2, WifiOff } from "lucide-react";
import { checkBackendConnectivity } from "@/lib/api";
import { cn } from "@/lib/utils";

export function BackendStatusPill({ className }: { className?: string }) {
  const { data, isLoading } = useQuery({
    queryKey: ["backend-connectivity"],
    queryFn: checkBackendConnectivity,
    staleTime: 30_000,
    retry: false,
  });

  if (isLoading) {
    return (
      <span
        className={cn(
          "inline-flex items-center gap-1.5 rounded-full border border-slate-200 bg-slate-50 px-2.5 py-1 text-[11px] font-medium text-slate-600",
          className
        )}
      >
        <Loader2 className="h-3 w-3 animate-spin" />
        Checking API...
      </span>
    );
  }

  if (!data) return null;

  if (data.status === "connected") {
    return (
      <span
        title={data.message}
        className={cn(
          "inline-flex items-center gap-1.5 rounded-full border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-[11px] font-medium text-emerald-800",
          className
        )}
      >
        <CheckCircle2 className="h-3 w-3 text-emerald-600" />
        API Connected
      </span>
    );
  }

  if (data.status === "misconfigured") {
    return (
      <span
        title={data.message}
        className={cn(
          "inline-flex items-center gap-1.5 rounded-full border border-amber-300 bg-amber-50 px-2.5 py-1 text-[11px] font-medium text-amber-900",
          className
        )}
      >
        <AlertTriangle className="h-3 w-3 text-amber-700" />
        API URL Not Configured
      </span>
    );
  }

  return (
    <span
      title={data.message}
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border border-red-200 bg-red-50 px-2.5 py-1 text-[11px] font-medium text-red-800",
        className
      )}
    >
      <WifiOff className="h-3 w-3 text-red-600" />
      {data.status === "db_error" ? "Database Offline" : "Backend Unreachable"}
    </span>
  );
}
