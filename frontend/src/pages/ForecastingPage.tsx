import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Cpu } from "lucide-react";
import {
  Area,
  CartesianGrid,
  ComposedChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { apiClient } from "../api/client";
import { EmptyState, ErrorState, KpiCard, LoadingState } from "../components/CommonUI";
import { useAuth } from "../hooks/useAuth";

export function ForecastingPage() {
  const { hasPermission } = useAuth();
  const qc = useQueryClient();
  const [algorithm, setAlgorithm] = useState("random_forest");
  const [targetType, setTargetType] = useState("daily_sales");
  const [horizonDays, setHorizonDays] = useState(30);
  const [errorMsg, setErrorMsg] = useState("");

  const { data: runsData, isLoading, isError, refetch } = useQuery({
    queryKey: ["forecast-runs"],
    queryFn: async () => (await apiClient.get("/forecasting/runs/")).data,
  });

  const { data: compareData } = useQuery({
    queryKey: ["forecast-compare"],
    queryFn: async () => (await apiClient.get("/forecasting/compare/")).data,
  });

  const trainMutation = useMutation({
    mutationFn: async () =>
      (
        await apiClient.post("/forecasting/train/", {
          algorithm,
          target_type: targetType,
          horizon_days: horizonDays,
        })
      ).data,
    onSuccess: () => {
      setErrorMsg("");
      qc.invalidateQueries({ queryKey: ["forecast-runs"] });
      qc.invalidateQueries({ queryKey: ["forecast-compare"] });
    },
    onError: (err: unknown) => {
      const msg =
        (err as { response?: { data?: { error?: { message?: string }; detail?: string } } })?.response?.data?.error
          ?.message || "Failed to train forecast model.";
      setErrorMsg(msg);
    },
  });

  if (isLoading) return <LoadingState message="Loading demand forecasting models..." />;
  if (isError) return <ErrorState message="Failed to load forecasting runs." onRetry={() => refetch()} />;

  const runs = runsData?.results || [];
  const latestRun = runs[0];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-charcoal">Demand Forecasting & Machine Learning</h2>
          <p className="text-sm text-muted">
            Chronological train/test evaluation with statistical prediction intervals (not guaranteed outcomes)
          </p>
        </div>

        {hasPermission("forecasting:run") && (
          <div className="flex flex-wrap items-center gap-2">
            <select value={targetType} onChange={(e) => setTargetType(e.target.value)} className="input-field w-auto">
              <option value="daily_sales">Daily Sales Revenue</option>
              <option value="product_demand">Total Product Demand (Units)</option>
              <option value="category_demand">Category Demand (Units)</option>
            </select>
            <select value={algorithm} onChange={(e) => setAlgorithm(e.target.value)} className="input-field w-auto">
              <option value="random_forest">Random Forest</option>
              <option value="gradient_boosting">Gradient Boosting</option>
              <option value="linear_regression">Linear Regression</option>
              <option value="arima">ARIMA (Statistical)</option>
              <option value="exponential_smoothing">Exponential Smoothing</option>
            </select>
            <select
              value={horizonDays}
              onChange={(e) => setHorizonDays(Number(e.target.value))}
              className="input-field w-auto"
            >
              <option value={7}>7-Day Forecast</option>
              <option value={30}>30-Day Forecast</option>
              <option value={90}>90-Day Forecast</option>
            </select>
            <button
              type="button"
              onClick={() => trainMutation.mutate()}
              disabled={trainMutation.isPending}
              className="btn-primary"
            >
              <Cpu className="w-4 h-4" />
              {trainMutation.isPending ? "Training..." : "Train & Forecast"}
            </button>
          </div>
        )}
      </div>

      {errorMsg && (
        <div className="p-3 rounded-md bg-[#fef2f2] border border-[#fca5a5] text-xs text-[#991b1b]">{errorMsg}</div>
      )}

      {!latestRun ? (
        <EmptyState
          title="No forecast runs yet"
          description="Select an algorithm and horizon, then click 'Train & Forecast' to generate predictions."
        />
      ) : (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
            <KpiCard label="Active Model" value={latestRun.algorithm.replace("_", " ")} helper={`${latestRun.horizon_days}-day horizon`} />
            <KpiCard label="MAE" value={String(latestRun.mae ?? "N/A")} helper="Mean Absolute Error" />
            <KpiCard label="RMSE" value={String(latestRun.rmse ?? "N/A")} helper="Root Mean Squared Error" />
            <KpiCard label="MAPE" value={latestRun.mape !== null ? `${latestRun.mape}%` : "N/A"} helper="Mean Abs % Error" />
          </div>

          <div className="card p-5">
            <h3 className="text-sm font-semibold text-charcoal mb-4">
              Forecast Horizon ({latestRun.horizon_days} Days) with 95% Interval
            </h3>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <ComposedChart data={latestRun.results}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e5e2da" />
                  <XAxis dataKey="forecast_date" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Area type="monotone" dataKey="upper_bound" stroke="none" fill="#edf5f0" name="Upper Bound" />
                  <Line type="monotone" dataKey="predicted_value" stroke="#2d6a4f" strokeWidth={2} name="Predicted" />
                  <Line type="monotone" dataKey="lower_bound" stroke="#d97706" strokeDasharray="4 4" dot={false} name="Lower Bound" />
                </ComposedChart>
              </ResponsiveContainer>
            </div>
          </div>

          {compareData?.models?.length > 0 && (
            <div className="card overflow-x-auto">
              <div className="p-4 border-b border-border">
                <h3 className="text-sm font-semibold text-charcoal">Model Comparison & Training History</h3>
              </div>
              <table className="w-full text-sm">
                <thead className="bg-[#f2f0ea] text-left text-xs text-muted">
                  <tr>
                    <th className="p-3">Model</th>
                    <th className="p-3">Algorithm</th>
                    <th className="p-3">Target</th>
                    <th className="p-3">Horizon</th>
                    <th className="p-3 text-right">MAE</th>
                    <th className="p-3 text-right">RMSE</th>
                    <th className="p-3 text-right">MAPE</th>
                  </tr>
                </thead>
                <tbody>
                  {compareData.models.map((m: Record<string, string | number>) => (
                    <tr key={String(m.run_id)} className="border-t border-border">
                      <td className="p-3 font-medium">{m.model_name} (v{m.version})</td>
                      <td className="p-3">{m.algorithm}</td>
                      <td className="p-3">{m.target_type}</td>
                      <td className="p-3">{m.horizon_days}d</td>
                      <td className="p-3 text-right">{m.mae}</td>
                      <td className="p-3 text-right">{m.rmse}</td>
                      <td className="p-3 text-right">{m.mape !== null ? `${m.mape}%` : "N/A"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}
    </div>
  );
}
