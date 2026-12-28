import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, CheckCheck, Trash2 } from "lucide-react";
import { apiClient } from "../api/client";
import { EmptyState, ErrorState, LoadingState } from "../components/CommonUI";
import { useAuth } from "../hooks/useAuth";

export function NotificationsPage() {
  const { hasPermission } = useAuth();
  const qc = useQueryClient();

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ["notifications"],
    queryFn: async () => (await apiClient.get("/notifications/")).data,
  });

  const markReadMutation = useMutation({
    mutationFn: async (id: number) => apiClient.post(`/notifications/${id}/mark_read/`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["notifications"] }),
  });

  const markAllMutation = useMutation({
    mutationFn: async () => apiClient.post("/notifications/mark_all_read/"),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["notifications"] }),
  });

  const deleteMutation = useMutation({
    mutationFn: async (id: number) => apiClient.delete(`/notifications/${id}/`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["notifications"] }),
  });

  if (isLoading) return <LoadingState message="Loading notification center..." />;
  if (isError) return <ErrorState message="Failed to load notifications." onRetry={() => refetch()} />;

  const items = data?.results || [];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-charcoal">Notifications & Alerts</h2>
          <p className="text-sm text-muted">Low-stock, import, forecast, and operational alerts</p>
        </div>
        {hasPermission("notifications:manage") && items.length > 0 && (
          <button
            type="button"
            onClick={() => markAllMutation.mutate()}
            disabled={markAllMutation.isPending}
            className="btn-secondary"
          >
            <CheckCheck className="w-4 h-4" />
            Mark All Read
          </button>
        )}
      </div>

      {items.length === 0 ? (
        <EmptyState title="No notifications" description="You are all caught up." />
      ) : (
        <div className="space-y-3">
          {items.map((n: { id: number; title: string; message: string; severity: string; is_read: boolean; created_at: string }) => (
            <div
              key={n.id}
              className={`card p-4 flex items-start justify-between gap-4 ${n.is_read ? "opacity-70" : "border-l-4 border-l-forest"}`}
            >
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-sm font-semibold text-charcoal">{n.title}</span>
                  <span className="text-[11px] px-2 py-0.5 rounded bg-canvas border border-border uppercase">
                    {n.severity}
                  </span>
                </div>
                <p className="text-sm text-muted mt-1">{n.message}</p>
              </div>
              {hasPermission("notifications:manage") && (
                <div className="flex items-center gap-1.5 shrink-0">
                  {!n.is_read && (
                    <button
                      type="button"
                      onClick={() => markReadMutation.mutate(n.id)}
                      className="btn-secondary py-1 px-2 text-xs"
                    >
                      <Check className="w-3.5 h-3.5" />
                      Mark Read
                    </button>
                  )}
                  <button
                    type="button"
                    onClick={() => deleteMutation.mutate(n.id)}
                    className="btn-danger py-1 px-2 text-xs"
                    aria-label="Delete notification"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
