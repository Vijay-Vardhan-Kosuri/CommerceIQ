import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Download, Play, Save } from "lucide-react";
import { apiClient, downloadBlob } from "../api/client";
import { useAuth } from "../hooks/useAuth";

export function SqlWorkspacePage() {
  const { hasPermission } = useAuth();
  const qc = useQueryClient();
  const [sqlText, setSqlText] = useState(
    "SELECT region, COUNT(*) AS orders, ROUND(SUM(net_amount), 2) AS net_revenue\nFROM orders\nGROUP BY region\nORDER BY net_revenue DESC"
  );
  const [queryName, setQueryName] = useState("");
  const [result, setResult] = useState<{
    columns: string[];
    rows: Array<Record<string, unknown>>;
    row_count: number;
    execution_time_ms: number;
  } | null>(null);
  const [errorMsg, setErrorMsg] = useState("");

  const { data: savedQueries } = useQuery({
    queryKey: ["saved-queries"],
    queryFn: async () => (await apiClient.get("/sql-workspace/saved/")).data,
  });

  const { data: schemaData } = useQuery({
    queryKey: ["sql-schema"],
    queryFn: async () => (await apiClient.get("/sql-workspace/schema/")).data,
  });

  const executeMutation = useMutation({
    mutationFn: async () => (await apiClient.post("/sql-workspace/execute/", { sql_text: sqlText })).data,
    onSuccess: (res) => {
      setErrorMsg("");
      setResult(res);
    },
    onError: (err: unknown) => {
      const msg =
        (err as { response?: { data?: { error?: { message?: string }; detail?: string } } })?.response?.data?.error
          ?.message || "Query rejected or failed.";
      setErrorMsg(msg);
    },
  });

  const saveMutation = useMutation({
    mutationFn: async () =>
      (await apiClient.post("/sql-workspace/saved/", { name: queryName || "Untitled Query", sql_text: sqlText })).data,
    onSuccess: () => {
      setQueryName("");
      qc.invalidateQueries({ queryKey: ["saved-queries"] });
    },
  });

  const handleExport = async () => {
    const res = await apiClient.post("/sql-workspace/export/", { sql_text: sqlText }, { responseType: "blob" });
    downloadBlob(res.data, "sql_results.csv");
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-charcoal">SQL Analytics Workspace</h2>
          <p className="text-sm text-muted">Read-only analytical query runner against whitelisted e-commerce tables</p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {hasPermission("sql:execute") && (
            <button
              type="button"
              onClick={() => executeMutation.mutate()}
              disabled={executeMutation.isPending}
              className="btn-primary"
            >
              <Play className="w-4 h-4" />
              {executeMutation.isPending ? "Executing..." : "Execute Query"}
            </button>
          )}
          {hasPermission("sql:export") && (
            <button type="button" onClick={handleExport} className="btn-secondary">
              <Download className="w-4 h-4" />
              Export CSV
            </button>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        <div className="card p-4 space-y-4">
          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-muted mb-2">Saved Queries</h3>
            <div className="space-y-1.5">
              {(savedQueries || []).map((q: { id: number; name: string; sql_text: string }) => (
                <button
                  key={q.id}
                  type="button"
                  onClick={() => setSqlText(q.sql_text)}
                  className="w-full text-left px-2.5 py-1.5 rounded text-xs font-medium hover:bg-[#f2f0ea] text-charcoal"
                >
                  {q.name}
                </button>
              ))}
            </div>
          </div>

          <div className="border-t border-border pt-3">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-muted mb-2">Authorized Tables</h3>
            <div className="flex flex-wrap gap-1">
              {(schemaData?.allowed_tables || []).map((tbl: string) => (
                <span key={tbl} className="text-[11px] px-2 py-0.5 bg-canvas border border-border rounded">
                  {tbl}
                </span>
              ))}
            </div>
          </div>
        </div>

        <div className="lg:col-span-3 space-y-4">
          <div className="card p-4 space-y-3">
            <textarea
              aria-label="SQL Query Editor"
              rows={7}
              value={sqlText}
              onChange={(e) => setSqlText(e.target.value)}
              className="w-full font-mono text-xs p-3 bg-[#1f2421] text-[#f8f7f4] rounded-md focus:outline-none"
            />
            {hasPermission("sql:execute") && (
              <div className="flex items-center gap-2">
                <input
                  type="text"
                  placeholder="Query name to save..."
                  value={queryName}
                  onChange={(e) => setQueryName(e.target.value)}
                  className="input-field max-w-xs"
                />
                <button
                  type="button"
                  onClick={() => saveMutation.mutate()}
                  disabled={saveMutation.isPending}
                  className="btn-secondary"
                >
                  <Save className="w-4 h-4" />
                  Save Query
                </button>
              </div>
            )}
          </div>

          {errorMsg && (
            <div className="p-3 rounded-md bg-[#fef2f2] border border-[#fca5a5] text-xs text-[#991b1b]">
              {errorMsg}
            </div>
          )}

          {result && (
            <div className="card overflow-x-auto">
              <div className="px-4 py-2.5 border-b border-border flex items-center justify-between text-xs text-muted">
                <span>{result.row_count} rows returned</span>
                <span>Execution time: {result.execution_time_ms} ms</span>
              </div>
              <table className="w-full text-xs">
                <thead className="bg-[#f2f0ea] text-left">
                  <tr>
                    {result.columns.map((col) => (
                      <th key={col} className="p-2.5 font-semibold">
                        {col}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {result.rows.map((row, idx) => (
                    <tr key={idx} className="border-t border-border">
                      {result.columns.map((col) => (
                        <td key={col} className="p-2.5">
                          {String(row[col] ?? "")}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
