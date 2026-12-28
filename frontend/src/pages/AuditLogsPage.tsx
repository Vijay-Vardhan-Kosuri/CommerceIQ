import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../api/client";
import { ErrorState, LoadingState } from "../components/CommonUI";

export function AuditLogsPage() {
  const [search, setSearch] = useState("");
  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["audit-logs", search],
    queryFn: async () => (await apiClient.get("/audit-logs/", { params: { search: search || undefined } })).data,
  });

  if (isLoading) return <LoadingState message="Loading security audit logs..." />;
  if (isError) return <ErrorState message="Failed to load audit logs." onRetry={() => refetch()} />;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-charcoal">Audit Logs</h2>
          <p className="text-sm text-muted">Immutable trail of authentication, RBAC, data import, and export events</p>
        </div>
        <input
          type="text"
          placeholder="Filter by action or actor..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="input-field w-64"
        />
      </div>

      <div className="card overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-[#f2f0ea] text-left text-xs text-muted">
            <tr>
              <th className="p-3">Timestamp</th>
              <th className="p-3">Actor</th>
              <th className="p-3">Action</th>
              <th className="p-3">Resource</th>
              <th className="p-3">IP Address</th>
            </tr>
          </thead>
          <tbody>
            {(data?.results || []).map((log: Record<string, string | number>) => (
              <tr key={String(log.id)} className="border-t border-border">
                <td className="p-3 text-xs text-muted">{new Date(String(log.created_at)).toLocaleString()}</td>
                <td className="p-3 font-medium">{log.actor_email || "System"}</td>
                <td className="p-3 font-mono text-xs">{log.action}</td>
                <td className="p-3 text-xs">{log.resource_type} {log.resource_id ? `#${log.resource_id}` : ""}</td>
                <td className="p-3 text-xs text-muted">{log.ip_address || "-"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
