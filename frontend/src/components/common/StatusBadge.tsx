import { Badge } from "@/components/ui/badge";

export function StatusBadge({ status }: { status: string }) {
  const s = status.toLowerCase();
  if (s === "active" || s === "eligible" || s === "pass" || s === "completed" || s.includes("compatible (")) {
    return <Badge variant="success">{status}</Badge>;
  }
  if (s.includes("verification") || s.includes("conditional") || s === "in progress" || s === "under revision") {
    return <Badge variant="warning">{status}</Badge>;
  }
  if (s === "fail" || s === "ineligible" || s === "closed" || s === "blocked" || s.includes("prohibited")) {
    return <Badge variant="danger">{status}</Badge>;
  }
  return <Badge variant="secondary">{status}</Badge>;
}
