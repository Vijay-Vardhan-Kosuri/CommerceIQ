import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Download } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { apiClient, downloadBlob } from "../api/client";
import { ErrorState, KpiCard, LoadingState } from "../components/CommonUI";
import { useAuth } from "../hooks/useAuth";

export function SalesAnalyticsPage() {
  const { hasPermission } = useAuth();
  const [granularity, setGranularity] = useState("weekly");
  const [region, setRegion] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["sales-overview", granularity, region, startDate, endDate],
    queryFn: async () => {
      const res = await apiClient.get("/sales/overview/", {
        params: {
          granularity,
          region: region || undefined,
          start_date: startDate || undefined,
          end_date: endDate || undefined,
        },
      });
      return res.data;
    },
  });

  const handleExport = async () => {
    const res = await apiClient.get("/sales/export/", {
      params: { start_date: startDate || undefined, end_date: endDate || undefined },
      responseType: "blob",
    });
    downloadBlob(res.data, "sales_report.csv");
  };

  if (isLoading) return <LoadingState message="Loading sales analytics..." />;
  if (isError || !data) return <ErrorState message="Failed to load sales analytics." onRetry={() => refetch()} />;

  const s = data.summary;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-charcoal">Sales & Revenue Analytics</h2>
          <p className="text-sm text-muted">Gross vs. net revenue, discounts, refunds, and period growth</p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} className="input-field w-auto" />
          <input type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} className="input-field w-auto" />
          <select value={region} onChange={(e) => setRegion(e.target.value)} className="input-field w-auto">
            <option value="">All Regions</option>
            <option value="North America">North America</option>
            <option value="Europe">Europe</option>
            <option value="Asia Pacific">Asia Pacific</option>
          </select>
          <select value={granularity} onChange={(e) => setGranularity(e.target.value)} className="input-field w-auto">
            <option value="daily">Daily</option>
            <option value="weekly">Weekly</option>
            <option value="monthly">Monthly</option>
            <option value="yearly">Yearly</option>
          </select>
          {hasPermission("sales:export") && (
            <button type="button" onClick={handleExport} className="btn-primary">
              <Download className="w-4 h-4" />
              Export CSV
            </button>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KpiCard label="Gross Sales" value={`$${s.gross_sales.toLocaleString()}`} />
        <KpiCard label="Net Sales" value={`$${s.net_sales.toLocaleString()}`} delta={s.revenue_growth_pct} />
        <KpiCard label="Discounts & Refunds" value={`$${(s.discounts + s.refunds).toLocaleString()}`} helper={`${s.returns_units} units returned`} />
        <KpiCard label="Gross Profit" value={`$${s.gross_profit.toLocaleString()}`} helper={`Margin: ${s.profit_margin_pct}%`} />
      </div>

      <div className="card p-5">
        <h3 className="text-sm font-semibold text-charcoal mb-4">Net Sales & Order Volume</h3>
        <div className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data.series}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e2da" />
              <XAxis dataKey="period" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="net_sales" name="Net Sales ($)" fill="#2d6a4f" radius={[4, 4, 0, 0]} />
              <Bar dataKey="discounts" name="Discounts ($)" fill="#d97706" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
