import { CheckCircle2, AlertCircle, Clock, Cpu } from "lucide-react";
import type { AgentStageStatus } from "@/types/api";

export function AgentTimeline({
  stages,
  mode,
}: {
  stages: AgentStageStatus[];
  mode?: string;
}) {
  if (!stages || stages.length === 0) return null;

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Cpu className="h-4 w-4 text-[#0D7377]" />
          <h3 className="text-sm font-semibold text-[#0F2942]">Agent Activity Timeline</h3>
        </div>
        <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-medium text-slate-700">
          Execution Mode: {mode === "gemini_rag" ? "Live Gemini RAG" : "Deterministic Demo Engine"}
        </span>
      </div>

      <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
        {stages.map((st, idx) => (
          <div
            key={`${st.stage}-${idx}`}
            className="flex flex-col justify-between rounded-lg border border-slate-200 bg-slate-50/70 p-3"
          >
            <div className="flex items-start justify-between gap-2">
              <div className="flex items-center gap-2">
                {st.status === "completed" ? (
                  <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-600" />
                ) : st.status === "failed" ? (
                  <AlertCircle className="h-4 w-4 shrink-0 text-red-600" />
                ) : (
                  <Clock className="h-4 w-4 shrink-0 text-amber-600" />
                )}
                <span className="text-xs font-semibold text-[#0F2942]">
                  {idx + 1}. {st.stage}
                </span>
              </div>
              <span className="text-[11px] font-medium text-slate-500">{st.duration_ms} ms</span>
            </div>
            <p className="mt-1.5 text-xs text-slate-600">{st.detail}</p>
            <p className="mt-1 text-[11px] font-medium text-[#0D7377]">{st.agent_name}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
