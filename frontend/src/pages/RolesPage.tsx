import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../api/client";
import { ErrorState, LoadingState } from "../components/CommonUI";

export function RolesPage() {
  const { data: roles, isLoading, isError, refetch } = useQuery({
    queryKey: ["roles"],
    queryFn: async () => (await apiClient.get("/roles/")).data,
  });

  if (isLoading) return <LoadingState message="Loading RBAC roles and permissions..." />;
  if (isError) return <ErrorState message="Failed to load roles." onRetry={() => refetch()} />;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-charcoal">Roles & Permissions</h2>
        <p className="text-sm text-muted">Role hierarchy and granular capability matrix enforced at API and UI layers</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {(roles || []).map((role: { id: number; name: string; slug: string; hierarchy_level: number; description: string; permissions: Array<{ code: string }> }) => (
          <div key={role.id} className="card p-5 space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="text-base font-semibold text-charcoal">{role.name}</h3>
              <span className="text-xs px-2 py-0.5 rounded bg-forest-soft text-forest font-medium">
                Level {role.hierarchy_level}
              </span>
            </div>
            <p className="text-xs text-muted">{role.description}</p>
            <div className="flex flex-wrap gap-1.5 pt-1">
              {role.permissions.map((p) => (
                <span key={p.code} className="text-[11px] px-2 py-0.5 rounded bg-canvas border border-border">
                  {p.code}
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
