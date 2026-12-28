import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Download, Play } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { apiClient, downloadBlob } from "../api/client";
import { EmptyState, ErrorState, LoadingState } from "../components/CommonUI";
import { useAuth } from "../hooks/useAuth";

export function SegmentationPage() {
  const { hasPermission } = useAuth();
  const qc = useQueryClient();
  const [atRiskDays, setAtRiskDays] = useState(60);
  const [hibernatingDays, setHibernatingDays] = useState(120);
  const [lostDays, setLostDays] = useState(180);
  const [statusMsg, setStatusMsg] = useState("");

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["segmentation-summary"],
    queryFn: async () => (await apiClient.get("/segments/summary/")).data,
  });

  const runMutation = useMutation({
    mutationFn: async () =>
      (
        await apiClient.post("/segments/run/", {
          at_risk_recency_days: atRiskDays,
          hibernating_recency_days: hibernatingDays,
          lost_recency_days: lostDays,
        })
      ).data,
    onSuccess: (res) => {
      setStatusMsg(`Segmented ${res.customers_segmented} customers across ${res.segments_created} RFM groups.`);
      qc.invalidateQueries({ queryKey: ["segmentation-summary"] });
    },
  });

  const handleExport = async () => {
    const res = await apiClient.get("/segments/export/", { responseType: "blob" });
    downloadBlob(res.data, "rfm_segments.csv");
  };

  if (isLoading) return <LoadingState message="Loading RFM customer segments..." />;
  if (isError || !data) return <ErrorState message="Failed to load segmentation." onRetry={() => refetch()} />;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-charcoal">Customer RFM Segmentation</h2>
          <p className="text-sm text-muted">Recency, Frequency, and Monetary behavioral cohorts</p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {hasPermission("segmentation:run") && (
            <button
              type="button"
              onClick={() => runMutation.mutate()}
              disabled={runMutation.isPending}
              className="btn-primary"
            >
              <Play className="w-4 h-4" />
              {runMutation.isPending ? "Running RFM..." : "Run Segmentation"}
            </button>
          )}
          {hasPermission("customers:export") && (
            <button type="button" onClick={handleExport} className="btn-secondary">
              <Download className="w-4 h-4" />
              Export Segments
            </button>
          )}
        </div>
      </div>

      {statusMsg && (
        <div className="p-3 rounded-md bg-forest-soft border border-forest/20 text-xs text-forest font-medium">
          {statusMsg}
        </div>
      )}

      {hasPermission("segmentation:run") && (
        <div className="card p-4 grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div>
            <label className="block text-xs font-medium mb-1">At-Risk Recency (days)</label>
            <input
              type="number"
              value={atRiskDays}
              onChange={(e) => setAtRiskDays(Number(e.target.value))}
              className="input-field"
            />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Hibernating Recency (days)</label>
            <input
              type="number"
              value={hibernatingDays}
              onChange={(e) => setHibernatingDays(Number(e.target.value))}
              className="input-field"
            />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Lost Recency (days)</label>
            <input
              type="number"
              value={lostDays}
              onChange={(e) => setLostDays(Number(e.target.value))}
              className="input-field"
            />
          </div>
        </div>
      )}

      {data.segments.length === 0 ? (
        <EmptyState
          title="No RFM segments computed yet"
          description="Click 'Run Segmentation' to classify your customers into Champions, Loyal, At-Risk, and other RFM groups."
        />
      ) : (
        <>
          <div className="card p-5">
            <h3 className="text-sm font-semibold text-charcoal mb-4">Segment Revenue Comparison</h3>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.segments}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e5e2da" />
                  <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="total_revenue" name="Total Revenue ($)" fill="#2d6a4f" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-[#f2f0ea] text-left text-xs text-muted">
                <tr>
                  <th className="p-3">Segment</th>
                  <th className="p-3 text-right">Customers</th>
                  <th className="p-3 text-right">Total Revenue</th>
                  <th className="p-3 text-right">Avg Spend</th>
                  <th className="p-3 text-right">Avg Frequency</th>
                  <th className="p-3 text-right">Avg Recency (days)</th>
                </tr>
              </thead>
              <tbody>
                {data.segments.map((seg: Record<string, string | number>) => (
                  <tr key={String(seg.code)} className="border-t border-border">
                    <td className="p-3 font-medium text-charcoal">{seg.name}</td>
                    <td className="p-3 text-right">{seg.customer_count}</td>
                    <td className="p-3 text-right font-medium">${Number(seg.total_revenue).toLocaleString()}</td>
                    <td className="p-3 text-right">${seg.avg_monetary}</td>
                    <td className="p-3 text-right">{seg.avg_frequency}</td>
                    <td className="p-3 text-right">{seg.avg_recency}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}
