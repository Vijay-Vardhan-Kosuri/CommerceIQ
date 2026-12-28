import { useQuery } from "@tanstack/react-query";
import { Download } from "lucide-react";
import { apiClient, downloadBlob } from "../api/client";
import { ErrorState, KpiCard, LoadingState } from "../components/CommonUI";
import { useAuth } from "../hooks/useAuth";

export function CustomerAnalyticsPage() {
  const { hasPermission } = useAuth();
  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["customer-analytics"],
    queryFn: async () => (await apiClient.get("/customers/analytics/")).data,
  });

  const handleExport = async () => {
    const res = await apiClient.get("/customers/export/", { responseType: "blob" });
    downloadBlob(res.data, "customers_export.csv");
  };

  if (isLoading) return <LoadingState message="Analyzing customer cohorts and CLV..." />;
  if (isError || !data) return <ErrorState message="Failed to load customer analytics." onRetry={() => refetch()} />;

  const s = data.summary;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-charcoal">Customer Analytics</h2>
          <p className="text-sm text-muted">Lifetime value, retention, churn, cohorts, and geographic reach</p>
        </div>
        {hasPermission("customers:export") && (
          <button type="button" onClick={handleExport} className="btn-primary">
            <Download className="w-4 h-4" />
            Export Customers CSV
          </button>
        )}
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KpiCard label="Total Customers" value={s.total_customers.toLocaleString()} helper={`${s.returning_customers} returning`} />
        <KpiCard label="Estimated CLV" value={`$${s.estimated_clv.toLocaleString()}`} helper={`Avg Spend: $${s.avg_customer_spending}`} />
        <KpiCard label="Retention Rate" value={`${s.retention_rate_pct}%`} helper={`Freq: ${s.avg_purchase_frequency}x`} />
        <KpiCard label="Churn Rate" value={`${s.churn_rate_pct}%`} helper="90-day inactivity threshold" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card p-5">
          <h3 className="text-sm font-semibold text-charcoal mb-3">Cohort Retention</h3>
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border text-left text-xs text-muted">
                <th className="py-2">Cohort</th>
                <th className="py-2 text-right">Acquired</th>
                <th className="py-2 text-right">Retained</th>
                <th className="py-2 text-right">Retention %</th>
              </tr>
            </thead>
            <tbody>
              {(data.cohorts || []).map((c: { cohort: string; acquired: number; retained: number; retention_rate_pct: number }) => (
                <tr key={c.cohort} className="border-b border-border/60">
                  <td className="py-2 font-medium">{c.cohort}</td>
                  <td className="py-2 text-right">{c.acquired}</td>
                  <td className="py-2 text-right">{c.retained}</td>
                  <td className="py-2 text-right">{c.retention_rate_pct}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="card p-5">
          <h3 className="text-sm font-semibold text-charcoal mb-3">Top Customers by Spend</h3>
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border text-left text-xs text-muted">
                <th className="py-2">Customer</th>
                <th className="py-2">Region</th>
                <th className="py-2 text-right">Orders</th>
                <th className="py-2 text-right">Total Spent</th>
              </tr>
            </thead>
            <tbody>
              {(data.top_customers || []).slice(0, 10).map((c: { customer_id: number; full_name: string; region: string; order_count: number; total_spent: number }) => (
                <tr key={c.customer_id} className="border-b border-border/60">
                  <td className="py-2 font-medium">{c.full_name}</td>
                  <td className="py-2 text-muted">{c.region}</td>
                  <td className="py-2 text-right">{c.order_count}</td>
                  <td className="py-2 text-right font-medium">${c.total_spent.toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
