import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Eye, RotateCcw, Upload } from "lucide-react";
import { apiClient } from "../api/client";
import { ConfirmDialog, ErrorState, LoadingState } from "../components/CommonUI";
import { useAuth } from "../hooks/useAuth";

export function DataManagementPage() {
  const { hasPermission } = useAuth();
  const qc = useQueryClient();
  const [file, setFile] = useState<File | null>(null);
  const [entityType, setEntityType] = useState("products");
  const [preview, setPreview] = useState<{ total_rows: number; columns: string[]; preview: Array<Record<string, unknown>> } | null>(null);
  const [message, setMessage] = useState("");
  const [rollbackJobId, setRollbackJobId] = useState<number | null>(null);

  const { data: jobsData, isLoading, isError, refetch } = useQuery({
    queryKey: ["import-jobs"],
    queryFn: async () => (await apiClient.get("/imports/")).data,
  });

  const uploadMutation = useMutation({
    mutationFn: async (dryRun: boolean) => {
      if (!file) throw new Error("Select a CSV or XLSX file first.");
      const formData = new FormData();
      formData.append("file", file);
      formData.append("entity_type", entityType);
      formData.append("dry_run", String(dryRun));
      return (
        await apiClient.post("/imports/upload/", formData, {
          headers: { "Content-Type": "multipart/form-data" },
        })
      ).data;
    },
    onSuccess: (res, dryRun) => {
      if (dryRun) {
        setPreview(res);
        setMessage("");
      } else {
        setPreview(null);
        setMessage(`Imported ${res.imported_rows} rows (${res.duplicate_rows} duplicates skipped).`);
        qc.invalidateQueries({ queryKey: ["import-jobs"] });
      }
    },
    onError: (err: unknown) => {
      const msg =
        (err as { response?: { data?: { error?: { message?: string }; detail?: string } } })?.response?.data?.error
          ?.message || "Import failed validation.";
      setMessage(msg);
    },
  });

  const rollbackMutation = useMutation({
    mutationFn: async (id: number) => (await apiClient.post(`/imports/${id}/rollback/`)).data,
    onSuccess: () => {
      setRollbackJobId(null);
      qc.invalidateQueries({ queryKey: ["import-jobs"] });
    },
  });

  if (isLoading) return <LoadingState message="Loading import history..." />;
  if (isError) return <ErrorState message="Failed to load import jobs." onRetry={() => refetch()} />;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-charcoal">Data Import & Management</h2>
        <p className="text-sm text-muted">Upload CSV or Excel datasets with schema validation, preview, and rollback</p>
      </div>

      {hasPermission("datasets:import") && (
        <div className="card p-5 space-y-4">
          <div className="flex flex-wrap items-center gap-3">
            <select value={entityType} onChange={(e) => setEntityType(e.target.value)} className="input-field w-44">
              <option value="products">Products</option>
              <option value="customers">Customers</option>
            </select>
            <input
              type="file"
              accept=".csv,.xlsx,.xls"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="text-sm"
            />
            <button
              type="button"
              onClick={() => uploadMutation.mutate(true)}
              disabled={!file || uploadMutation.isPending}
              className="btn-secondary"
            >
              <Eye className="w-4 h-4" />
              Preview
            </button>
            <button
              type="button"
              onClick={() => uploadMutation.mutate(false)}
              disabled={!file || uploadMutation.isPending}
              className="btn-primary"
            >
              <Upload className="w-4 h-4" />
              {uploadMutation.isPending ? "Importing..." : "Import Dataset"}
            </button>
          </div>

          {message && <p className="text-xs font-medium text-forest">{message}</p>}

          {preview && (
            <div className="border border-border rounded p-3 bg-canvas overflow-x-auto">
              <p className="text-xs font-semibold mb-2">Preview ({preview.total_rows} total rows)</p>
              <table className="w-full text-xs">
                <thead>
                  <tr>
                    {preview.columns.map((c) => (
                      <th key={c} className="text-left p-1.5 border-b border-border">
                        {c}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {preview.preview.slice(0, 5).map((r, i) => (
                    <tr key={i}>
                      {preview.columns.map((c) => (
                        <td key={c} className="p-1.5 border-b border-border/50">
                          {String(r[c] ?? "")}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      <div className="card overflow-x-auto">
        <div className="p-4 border-b border-border">
          <h3 className="text-sm font-semibold text-charcoal">Import History</h3>
        </div>
        <table className="w-full text-sm">
          <thead className="bg-[#f2f0ea] text-left text-xs text-muted">
            <tr>
              <th className="p-3">Dataset</th>
              <th className="p-3">Entity</th>
              <th className="p-3">Status</th>
              <th className="p-3 text-right">Total</th>
              <th className="p-3 text-right">Imported</th>
              <th className="p-3 text-right">Duplicates</th>
              <th className="p-3 text-right">Errors</th>
              <th className="p-3 text-right">Action</th>
            </tr>
          </thead>
          <tbody>
            {(jobsData?.results || []).map((job: Record<string, string | number>) => (
              <tr key={String(job.id)} className="border-t border-border">
                <td className="p-3 font-medium">{job.dataset_name}</td>
                <td className="p-3">{job.entity_type}</td>
                <td className="p-3">{job.status}</td>
                <td className="p-3 text-right">{job.total_rows}</td>
                <td className="p-3 text-right">{job.imported_rows}</td>
                <td className="p-3 text-right">{job.duplicate_rows}</td>
                <td className="p-3 text-right">{job.error_rows}</td>
                <td className="p-3 text-right">
                  {job.status === "completed" && hasPermission("datasets:manage") && (
                    <button
                      type="button"
                      onClick={() => setRollbackJobId(Number(job.id))}
                      className="btn-secondary py-1 px-2 text-xs"
                    >
                      <RotateCcw className="w-3.5 h-3.5" />
                      Rollback
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <ConfirmDialog
        open={rollbackJobId !== null}
        title="Rollback Import Job"
        message="This will remove all records created by this import job. Continue?"
        confirmLabel="Rollback Import"
        loading={rollbackMutation.isPending}
        onCancel={() => setRollbackJobId(null)}
        onConfirm={() => rollbackJobId && rollbackMutation.mutate(rollbackJobId)}
      />
    </div>
  );
}
