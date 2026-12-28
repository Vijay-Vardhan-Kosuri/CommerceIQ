import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { PlusCircle } from "lucide-react";
import { apiClient } from "../api/client";
import { ErrorState, KpiCard, LoadingState } from "../components/CommonUI";
import { useAuth } from "../hooks/useAuth";

export function InventoryPage() {
  const { hasPermission } = useAuth();
  const qc = useQueryClient();
  const [adjustingId, setAdjustingId] = useState<number | null>(null);
  const [delta, setDelta] = useState(25);

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["inventory-analytics"],
    queryFn: async () => (await apiClient.get("/inventory/analytics/")).data,
  });

  const adjustMutation = useMutation({
    mutationFn: async ({ id, quantity_delta }: { id: number; quantity_delta: number }) =>
      (
        await apiClient.post(`/inventory/${id}/adjust/`, {
          quantity_delta,
          movement_type: quantity_delta >= 0 ? "restock" : "adjustment",
          reference: "UI-RESTOCK",
        })
      ).data,
    onSuccess: () => {
      setAdjustingId(null);
      qc.invalidateQueries({ queryKey: ["inventory-analytics"] });
    },
  });

  if (isLoading) return <LoadingState message="Loading inventory analytics..." />;
  if (isError || !data) return <ErrorState message="Failed to load inventory." onRetry={() => refetch()} />;

  const s = data.summary;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-charcoal">Inventory Analytics & Reorder Intelligence</h2>
        <p className="text-sm text-muted">Stock health, days remaining, turnover, and demand-linked reorder quantities</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
        <KpiCard label="Total SKUs" value={String(s.total_skus)} />
        <KpiCard label="Units On Hand" value={s.total_units_on_hand.toLocaleString()} />
        <KpiCard label="Low Stock Alerts" value={String(s.low_stock_count)} />
        <KpiCard label="Out of Stock" value={String(s.out_of_stock_count)} />
      </div>

      <div className="card overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-[#f2f0ea] text-left text-xs text-muted">
            <tr>
              <th className="p-3">SKU</th>
              <th className="p-3">Product</th>
              <th className="p-3 text-right">Available</th>
              <th className="p-3 text-right">Reorder Pt</th>
              <th className="p-3 text-right">30d Demand</th>
              <th className="p-3 text-right">Days Left</th>
              <th className="p-3 text-right">Rec. Reorder</th>
              <th className="p-3">Status</th>
              {hasPermission("inventory:manage") && <th className="p-3 text-right">Action</th>}
            </tr>
          </thead>
          <tbody>
            {data.items.map((item: Record<string, string | number>) => (
              <tr key={String(item.inventory_id)} className="border-t border-border">
                <td className="p-3 text-muted">{item.sku}</td>
                <td className="p-3 font-medium text-charcoal">{item.name}</td>
                <td className="p-3 text-right">{item.available_quantity}</td>
                <td className="p-3 text-right">{item.reorder_point}</td>
                <td className="p-3 text-right">{item.predicted_30d_demand}</td>
                <td className="p-3 text-right">{item.days_of_inventory_remaining}d</td>
                <td className="p-3 text-right font-medium">{item.recommended_reorder_qty}</td>
                <td className="p-3">
                  <span
                    className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                      item.stock_status === "healthy"
                        ? "bg-forest-soft text-forest"
                        : item.stock_status === "low_stock"
                        ? "bg-amberwarm-soft text-amberwarm"
                        : "bg-[#fee2e2] text-[#991b1b]"
                    }`}
                  >
                    {String(item.stock_status).replace("_", " ")}
                  </span>
                </td>
                {hasPermission("inventory:manage") && (
                  <td className="p-3 text-right">
                    {adjustingId === Number(item.inventory_id) ? (
                      <div className="inline-flex items-center gap-1">
                        <input
                          type="number"
                          value={delta}
                          onChange={(e) => setDelta(Number(e.target.value))}
                          className="input-field w-20 py-1 text-xs"
                        />
                        <button
                          type="button"
                          onClick={() => adjustMutation.mutate({ id: Number(item.inventory_id), quantity_delta: delta })}
                          className="btn-primary py-1 px-2 text-xs"
                          disabled={adjustMutation.isPending}
                        >
                          Save
                        </button>
                        <button
                          type="button"
                          onClick={() => setAdjustingId(null)}
                          className="btn-secondary py-1 px-2 text-xs"
                        >
                          Cancel
                        </button>
                      </div>
                    ) : (
                      <button
                        type="button"
                        onClick={() => {
                          setAdjustingId(Number(item.inventory_id));
                          setDelta(Math.max(10, Number(item.recommended_reorder_qty) || 25));
                        }}
                        className="btn-secondary py-1 px-2.5 text-xs"
                      >
                        <PlusCircle className="w-3.5 h-3.5" />
                        Restock
                      </button>
                    )}
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
