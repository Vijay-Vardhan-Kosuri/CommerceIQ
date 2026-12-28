import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Calendar, Download, Plus, Trash2 } from "lucide-react";
import { apiClient, downloadBlob } from "../api/client";
import { ConfirmDialog, ErrorState, LoadingState } from "../components/CommonUI";
import { useAuth } from "../hooks/useAuth";

export function ReportsPage() {
  const { hasPermission } = useAuth();
  const qc = useQueryClient();
  const [name, setName] = useState("");
  const [reportType, setReportType] = useState("sales");
  const [deleteId, setDeleteId] = useState<number | null>(null);
  const [scheduleId, setScheduleId] = useState<number | null>(null);
  const [frequency, setFrequency] = useState("weekly");

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["reports"],
    queryFn: async () => (await apiClient.get("/reports/")).data,
  });

  const createMutation = useMutation({
    mutationFn: async () => (await apiClient.post("/reports/", { name: name || `${reportType} report`, report_type: reportType })).data,
    onSuccess: () => {
      setName("");
      qc.invalidateQueries({ queryKey: ["reports"] });
    },
  });

  const deleteMutation = useMutation({
    mutationFn: async (id: number) => apiClient.delete(`/reports/${id}/`),
    onSuccess: () => {
      setDeleteId(null);
      qc.invalidateQueries({ queryKey: ["reports"] });
    },
  });

  const scheduleMutation = useMutation({
    mutationFn: async (id: number) =>
      (await apiClient.post(`/reports/${id}/schedule/`, { frequency, export_format: "pdf" })).data,
    onSuccess: () => {
      setScheduleId(null);
      qc.invalidateQueries({ queryKey: ["reports"] });
    },
  });

  const handleExport = async (id: number, fmt: "csv" | "xlsx" | "pdf") => {
    const res = await apiClient.get(`/reports/${id}/export/`, {
      params: { export_format: fmt },
      responseType: "blob",
    });
    downloadBlob(res.data, `report_${id}.${fmt}`);
  };

  if (isLoading) return <LoadingState message="Loading BI reports..." />;
  if (isError) return <ErrorState message="Failed to load reports." onRetry={() => refetch()} />;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-charcoal">Reports & Business Intelligence</h2>
        <p className="text-sm text-muted">Create, schedule, and export analytical reports in PDF, CSV, or Excel</p>
      </div>

      {hasPermission("reports:create") && (
        <div className="card p-4 flex flex-wrap items-center gap-3">
          <input
            type="text"
            placeholder="Report title..."
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="input-field max-w-xs"
          />
          <select value={reportType} onChange={(e) => setReportType(e.target.value)} className="input-field w-44">
            <option value="sales">Sales Report</option>
            <option value="product">Product Report</option>
            <option value="customer">Customer Report</option>
            <option value="inventory">Inventory Report</option>
            <option value="revenue">Revenue Report</option>
            <option value="forecast">Forecast Report</option>
          </select>
          <button
            type="button"
            onClick={() => createMutation.mutate()}
            disabled={createMutation.isPending}
            className="btn-primary"
          >
            <Plus className="w-4 h-4" />
            {createMutation.isPending ? "Generating..." : "Create Report"}
          </button>
        </div>
      )}

      <div className="card overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-[#f2f0ea] text-left text-xs text-muted">
            <tr>
              <th className="p-3">Report Name</th>
              <th className="p-3">Type</th>
              <th className="p-3">Created By</th>
              <th className="p-3">Schedules</th>
              <th className="p-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody>
            {(data?.results || []).map((r: { id: number; name: string; report_type: string; created_by_email: string; schedules: Array<{ frequency: string }> }) => (
              <tr key={r.id} className="border-t border-border">
                <td className="p-3 font-medium text-charcoal">{r.name}</td>
                <td className="p-3 capitalize">{r.report_type}</td>
                <td className="p-3 text-muted">{r.created_by_email}</td>
                <td className="p-3 text-xs">{r.schedules.length > 0 ? r.schedules.map((s) => s.frequency).join(", ") : "On-demand"}</td>
                <td className="p-3 text-right space-x-1.5">
                  {hasPermission("reports:export") && (
                    <>
                      <button type="button" onClick={() => handleExport(r.id, "csv")} className="btn-secondary py-1 px-2 text-xs">
                        <Download className="w-3 h-3" /> CSV
                      </button>
                      <button type="button" onClick={() => handleExport(r.id, "xlsx")} className="btn-secondary py-1 px-2 text-xs">
                        <Download className="w-3 h-3" /> Excel
                      </button>
                      <button type="button" onClick={() => handleExport(r.id, "pdf")} className="btn-secondary py-1 px-2 text-xs">
                        <Download className="w-3 h-3" /> PDF
                      </button>
                    </>
                  )}
                  {hasPermission("reports:create") && (
                    <>
                      <button type="button" onClick={() => setScheduleId(r.id)} className="btn-secondary py-1 px-2 text-xs">
                        <Calendar className="w-3 h-3" /> Schedule
                      </button>
                      <button type="button" onClick={() => setDeleteId(r.id)} className="btn-danger py-1 px-2 text-xs">
                        <Trash2 className="w-3 h-3" />
                      </button>
                    </>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {scheduleId !== null && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="card max-w-sm w-full p-5 space-y-4">
            <h3 className="text-base font-semibold">Schedule Report</h3>
            <select value={frequency} onChange={(e) => setFrequency(e.target.value)} className="input-field">
              <option value="daily">Daily</option>
              <option value="weekly">Weekly</option>
              <option value="monthly">Monthly</option>
            </select>
            <div className="flex justify-end gap-2">
              <button type="button" onClick={() => setScheduleId(null)} className="btn-secondary">Cancel</button>
              <button type="button" onClick={() => scheduleMutation.mutate(scheduleId)} className="btn-primary">
                Save Schedule
              </button>
            </div>
          </div>
        </div>
      )}

      <ConfirmDialog
        open={deleteId !== null}
        title="Delete Report"
        message="Are you sure you want to delete this saved report?"
        confirmLabel="Delete"
        loading={deleteMutation.isPending}
        onCancel={() => setDeleteId(null)}
        onConfirm={() => deleteId && deleteMutation.mutate(deleteId)}
      />
    </div>
  );
}
