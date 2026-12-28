import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { GitCompare } from "lucide-react";
import { apiClient } from "../api/client";
import { ErrorState, LoadingState } from "../components/CommonUI";

export function ProductAnalyticsPage() {
  const [category, setCategory] = useState("");
  const [search, setSearch] = useState("");
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [comparison, setComparison] = useState<Array<Record<string, string | number>>>([]);

  const { data: categories } = useQuery({
    queryKey: ["product-categories"],
    queryFn: async () => (await apiClient.get("/products/categories/")).data,
  });

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["product-analytics", category],
    queryFn: async () =>
      (await apiClient.get("/products/analytics/", { params: { category: category || undefined } })).data,
  });

  const toggleSelect = (id: number) => {
    setSelectedIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id].slice(-4)));
  };

  const handleCompare = async () => {
    if (selectedIds.length < 2) return;
    const res = await apiClient.get("/products/compare/", { params: { ids: selectedIds.join(",") } });
    setComparison(res.data.results || []);
  };

  if (isLoading) return <LoadingState message="Analyzing product performance..." />;
  if (isError || !data) return <ErrorState message="Failed to load product analytics." onRetry={() => refetch()} />;

  const filteredProducts = (data.products || []).filter(
    (p: { name: string; sku: string }) =>
      p.name.toLowerCase().includes(search.toLowerCase()) || p.sku.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-charcoal">Product Performance Analytics</h2>
          <p className="text-sm text-muted">Rankings, profitability, revenue contribution, and product comparison</p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <input
            type="text"
            placeholder="Search SKU or product..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="input-field w-56"
          />
          <select value={category} onChange={(e) => setCategory(e.target.value)} className="input-field w-44">
            <option value="">All Categories</option>
            {(categories || []).map((c: { id: number; name: string }) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
          <button
            type="button"
            onClick={handleCompare}
            disabled={selectedIds.length < 2}
            className="btn-primary"
          >
            <GitCompare className="w-4 h-4" />
            Compare ({selectedIds.length})
          </button>
        </div>
      </div>

      {comparison.length > 0 && (
        <div className="card p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-charcoal">Product Comparison</h3>
            <button type="button" onClick={() => setComparison([])} className="text-xs text-muted hover:underline">
              Clear
            </button>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {comparison.map((item) => (
              <div key={String(item.id)} className="p-4 border border-border rounded-md bg-canvas space-y-1 text-xs">
                <p className="font-semibold text-charcoal text-sm">{item.name}</p>
                <p className="text-muted">SKU: {item.sku}</p>
                <p>Price: ${item.unit_price}</p>
                <p>Units Sold: {item.units_sold}</p>
                <p>Revenue: ${Number(item.revenue).toLocaleString()}</p>
                <p>Margin: {item.profit_margin_pct}%</p>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="card overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-[#f2f0ea] text-left text-xs text-muted">
            <tr>
              <th className="p-3">Compare</th>
              <th className="p-3">Rank</th>
              <th className="p-3">SKU</th>
              <th className="p-3">Product</th>
              <th className="p-3">Category</th>
              <th className="p-3 text-right">Units</th>
              <th className="p-3 text-right">Revenue</th>
              <th className="p-3 text-right">Profit</th>
              <th className="p-3 text-right">Margin</th>
              <th className="p-3 text-right">Return %</th>
            </tr>
          </thead>
          <tbody>
            {filteredProducts.map((p: Record<string, string | number>) => (
              <tr key={String(p.product_id)} className="border-t border-border hover:bg-canvas/60">
                <td className="p-3">
                  <input
                    type="checkbox"
                    checked={selectedIds.includes(Number(p.product_id))}
                    onChange={() => toggleSelect(Number(p.product_id))}
                    aria-label={`Select ${p.name}`}
                  />
                </td>
                <td className="p-3 font-medium">#{p.rank}</td>
                <td className="p-3 text-muted">{p.sku}</td>
                <td className="p-3 font-medium text-charcoal">{p.name}</td>
                <td className="p-3">{p.category}</td>
                <td className="p-3 text-right">{p.units_sold}</td>
                <td className="p-3 text-right font-medium">${Number(p.revenue).toLocaleString()}</td>
                <td className="p-3 text-right">${Number(p.gross_profit).toLocaleString()}</td>
                <td className="p-3 text-right">{p.profit_margin_pct}%</td>
                <td className="p-3 text-right">{p.return_rate_pct}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
