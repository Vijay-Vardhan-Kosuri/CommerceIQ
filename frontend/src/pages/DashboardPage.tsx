import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Download, RefreshCw } from "lucide-react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { apiClient, downloadBlob } from "../api/client";
import { EmptyState, ErrorState, KpiCard, LoadingState } from "../components/CommonUI";
import { useAuth } from "../hooks/useAuth";
import type { DashboardResponse } from "../types";

export function DashboardPage() {
  const { hasPermission } = useAuth();
  const [granularity, setGranularity] = useState("daily");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [exporting, setExporting] = useState(false);

  const { data, isLoading, isError, refetch, isFetching } = useQuery({
    queryKey: ["dashboard", granularity, startDate, endDate],
    queryFn: async () => {
      const res = await apiClient.get<DashboardResponse>("/dashboard/summary/", {
        params: { granularity, start_date: startDate || undefined, end_date: endDate || undefined },
      });
      return res.data;
    },
  });

  const handleExport = async () => {
    setExporting(true);
    try {
      const res = await apiClient.get("/dashboard/export/", {
        params: { start_date: startDate || undefined, end_date: endDate || undefined },
        responseType: "blob",
      });
      downloadBlob(res.data, "executive_dashboard.csv");
    } finally {
      setExporting(false);
    }
  };

  if (isLoading) return <LoadingState message="Calculating executive KPIs..." />;
  if (isError || !data) return <ErrorState message="Unable to load executive dashboard." onRetry={() => refetch()} />;

  const k = data.kpis;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-charcoal">Executive Analytics Dashboard</h2>
          <p className="text-sm text-muted">
            Window: {data.filters.start_date} to {data.filters.end_date}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <input
            type="date"
            aria-label="Start Date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
            className="input-field w-auto"
          />
          <input
            type="date"
            aria-label="End Date"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
            className="input-field w-auto"
          />
          <select
            aria-label="Granularity"
            value={granularity}
            onChange={(e) => setGranularity(e.target.value)}
            className="input-field w-auto"
          >
            <option value="daily">Daily</option>
            <option value="weekly">Weekly</option>
            <option value="monthly">Monthly</option>
            <option value="yearly">Yearly</option>
          </select>
          <button type="button" onClick={() => refetch()} disabled={isFetching} className="btn-secondary">
            <RefreshCw className={`w-4 h-4 ${isFetching ? "animate-spin" : ""}`} />
            Refresh
          </button>
          {hasPermission("dashboard:export") && (
            <button type="button" onClick={handleExport} disabled={exporting} className="btn-primary">
              <Download className="w-4 h-4" />
              {exporting ? "Exporting..." : "Export CSV"}
            </button>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KpiCard label="Total Revenue" value={`$${k.total_revenue.toLocaleString()}`} delta={k.revenue_growth_pct} />
        <KpiCard label="Total Orders" value={k.total_orders.toLocaleString()} delta={k.sales_growth_pct} />
        <KpiCard label="Gross Profit" value={`$${k.gross_profit.toLocaleString()}`} helper={`Margin: ${k.profit_margin_pct}%`} />
        <KpiCard label="Avg Order Value" value={`$${k.average_order_value.toFixed(2)}`} helper={`${k.total_units_sold.toLocaleString()} units sold`} />
        <KpiCard label="Total Customers" value={k.total_customers.toLocaleString()} />
        <KpiCard label="Retention Rate" value={`${k.customer_retention_rate_pct}%`} />
        <KpiCard label="Active Products" value={k.total_products.toLocaleString()} />
        <KpiCard label="Profit Margin" value={`${k.profit_margin_pct}%`} />
      </div>

      {data.revenue_trend.length === 0 ? (
        <EmptyState
          title="No orders in selected range"
          description="Adjust the date filters or import/seed e-commerce order data to view trends."
        />
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="card p-5 lg:col-span-2">
            <h3 className="text-sm font-semibold text-charcoal mb-4">Revenue Trend</h3>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={data.revenue_trend}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e5e2da" />
                  <XAxis dataKey="period" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Area type="monotone" dataKey="revenue" stroke="#2d6a4f" fill="#edf5f0" strokeWidth={2} />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card p-5">
            <h3 className="text-sm font-semibold text-charcoal mb-4">Regional Sales</h3>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.regional_sales} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" stroke="#e5e2da" />
                  <XAxis type="number" tick={{ fontSize: 11 }} />
                  <YAxis dataKey="region" type="category" width={100} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="revenue" fill="#d97706" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card p-5">
          <h3 className="text-sm font-semibold text-charcoal mb-3">Top Performing Products</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border text-left text-xs text-muted">
                  <th className="py-2">Product</th>
                  <th className="py-2 text-right">Units</th>
                  <th className="py-2 text-right">Revenue</th>
                </tr>
              </thead>
              <tbody>
                {data.top_products.map((p) => (
                  <tr key={p.product_id} className="border-b border-border/60">
                    <td className="py-2 font-medium text-charcoal">{p.name}</td>
                    <td className="py-2 text-right">{p.units_sold}</td>
                    <td className="py-2 text-right font-medium">${p.revenue.toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="card p-5">
          <h3 className="text-sm font-semibold text-charcoal mb-3">Top Categories</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border text-left text-xs text-muted">
                  <th className="py-2">Category</th>
                  <th className="py-2 text-right">Units</th>
                  <th className="py-2 text-right">Revenue</th>
                </tr>
              </thead>
              <tbody>
                {data.top_categories.map((c) => (
                  <tr key={c.category} className="border-b border-border/60">
                    <td className="py-2 font-medium text-charcoal">{c.category}</td>
                    <td className="py-2 text-right">{c.units_sold}</td>
                    <td className="py-2 text-right font-medium">${c.revenue.toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
