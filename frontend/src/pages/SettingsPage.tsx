import { useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Save } from "lucide-react";
import { apiClient } from "../api/client";
import { ErrorState, LoadingState } from "../components/CommonUI";
import { useAuth } from "../hooks/useAuth";

export function SettingsPage() {
  const { hasPermission } = useAuth();
  const qc = useQueryClient();
  const [name, setName] = useState("");
  const [currency, setCurrency] = useState("USD");
  const [threshold, setThreshold] = useState(15);
  const [savedMsg, setSavedMsg] = useState("");

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["business-settings"],
    queryFn: async () => (await apiClient.get("/settings/")).data,
  });

  useEffect(() => {
    if (data) {
      setName(data.name || "");
      setCurrency(data.currency || "USD");
      setThreshold(data.low_stock_threshold ?? 15);
    }
  }, [data]);

  const saveMutation = useMutation({
    mutationFn: async () =>
      (await apiClient.patch("/settings/", { name, currency, low_stock_threshold: threshold })).data,
    onSuccess: () => {
      setSavedMsg("Settings saved successfully.");
      qc.invalidateQueries({ queryKey: ["business-settings"] });
    },
  });

  if (isLoading) return <LoadingState message="Loading system settings..." />;
  if (isError) return <ErrorState message="Failed to load settings." onRetry={() => refetch()} />;

  return (
    <div className="space-y-6 max-w-2xl">
      <div>
        <h2 className="text-2xl font-bold text-charcoal">System & Business Settings</h2>
        <p className="text-sm text-muted">Configure workspace currency, thresholds, and operational defaults</p>
      </div>

      <div className="card p-6 space-y-4">
        <div>
          <label className="block text-xs font-medium mb-1">Business Name</label>
          <input value={name} onChange={(e) => setName(e.target.value)} className="input-field" disabled={!hasPermission("settings:manage")} />
        </div>
        <div>
          <label className="block text-xs font-medium mb-1">Default Currency</label>
          <input value={currency} onChange={(e) => setCurrency(e.target.value)} className="input-field" disabled={!hasPermission("settings:manage")} />
        </div>
        <div>
          <label className="block text-xs font-medium mb-1">Global Low-Stock Threshold</label>
          <input type="number" value={threshold} onChange={(e) => setThreshold(Number(e.target.value))} className="input-field" disabled={!hasPermission("settings:manage")} />
        </div>
        {savedMsg && <p className="text-xs text-forest font-medium">{savedMsg}</p>}
        {hasPermission("settings:manage") && (
          <button type="button" onClick={() => saveMutation.mutate()} disabled={saveMutation.isPending} className="btn-primary">
            <Save className="w-4 h-4" />
            {saveMutation.isPending ? "Saving..." : "Save Settings"}
          </button>
        )}
      </div>
    </div>
  );
}
