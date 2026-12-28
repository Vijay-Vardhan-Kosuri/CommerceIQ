import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { UserPlus } from "lucide-react";
import { apiClient } from "../api/client";
import { ErrorState, LoadingState } from "../components/CommonUI";
import { useAuth } from "../hooks/useAuth";

export function UsersPage() {
  const { hasPermission } = useAuth();
  const qc = useQueryClient();
  const [showCreate, setShowCreate] = useState(false);
  const [email, setEmail] = useState("");
  const [fullName, setFullName] = useState("");
  const [password, setPassword] = useState("");
  const [roleSlug, setRoleSlug] = useState("viewer");
  const [errorMsg, setErrorMsg] = useState("");

  const { data: usersData, isLoading, isError, refetch } = useQuery({
    queryKey: ["users"],
    queryFn: async () => (await apiClient.get("/users/")).data,
  });

  const { data: rolesData } = useQuery({
    queryKey: ["roles"],
    queryFn: async () => (await apiClient.get("/roles/")).data,
  });

  const createMutation = useMutation({
    mutationFn: async () =>
      (
        await apiClient.post("/users/", {
          email,
          full_name: fullName,
          password,
          role_slugs: [roleSlug],
        })
      ).data,
    onSuccess: () => {
      setShowCreate(false);
      setEmail("");
      setFullName("");
      setPassword("");
      setErrorMsg("");
      qc.invalidateQueries({ queryKey: ["users"] });
    },
    onError: () => setErrorMsg("Failed to create user. Check email uniqueness and password policy."),
  });

  const toggleActiveMutation = useMutation({
    mutationFn: async ({ id, active }: { id: number; active: boolean }) =>
      apiClient.post(`/users/${id}/${active ? "deactivate" : "activate"}/`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["users"] }),
  });

  if (isLoading) return <LoadingState message="Loading users..." />;
  if (isError) return <ErrorState message="Failed to load users." onRetry={() => refetch()} />;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-charcoal">User Management</h2>
          <p className="text-sm text-muted">Manage workspace users, activation status, and role assignments</p>
        </div>
        {hasPermission("users:manage") && (
          <button type="button" onClick={() => setShowCreate((v) => !v)} className="btn-primary">
            <UserPlus className="w-4 h-4" />
            Add User
          </button>
        )}
      </div>

      {showCreate && (
        <div className="card p-5 space-y-4">
          <h3 className="text-sm font-semibold">Create New User</h3>
          {errorMsg && <p className="text-xs text-[#b91c1c]">{errorMsg}</p>}
          <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
            <input placeholder="Full Name" value={fullName} onChange={(e) => setFullName(e.target.value)} className="input-field" />
            <input type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} className="input-field" />
            <input type="password" placeholder="Password (min 8 chars)" value={password} onChange={(e) => setPassword(e.target.value)} className="input-field" />
            <select value={roleSlug} onChange={(e) => setRoleSlug(e.target.value)} className="input-field">
              {(rolesData || []).map((r: { slug: string; name: string }) => (
                <option key={r.slug} value={r.slug}>{r.name}</option>
              ))}
            </select>
          </div>
          <div className="flex justify-end gap-2">
            <button type="button" onClick={() => setShowCreate(false)} className="btn-secondary">Cancel</button>
            <button type="button" onClick={() => createMutation.mutate()} disabled={createMutation.isPending} className="btn-primary">
              Save User
            </button>
          </div>
        </div>
      )}

      <div className="card overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-[#f2f0ea] text-left text-xs text-muted">
            <tr>
              <th className="p-3">Full Name</th>
              <th className="p-3">Email</th>
              <th className="p-3">Roles</th>
              <th className="p-3">Status</th>
              {hasPermission("users:manage") && <th className="p-3 text-right">Action</th>}
            </tr>
          </thead>
          <tbody>
            {(usersData?.results || []).map((u: { id: number; full_name: string; email: string; is_active: boolean; roles: Array<{ name: string }> }) => (
              <tr key={u.id} className="border-t border-border">
                <td className="p-3 font-medium text-charcoal">{u.full_name}</td>
                <td className="p-3 text-muted">{u.email}</td>
                <td className="p-3">{u.roles.map((r) => r.name).join(", ") || "None"}</td>
                <td className="p-3">
                  <span className={`px-2 py-0.5 rounded-full text-xs ${u.is_active ? "bg-forest-soft text-forest" : "bg-[#fee2e2] text-[#991b1b]"}`}>
                    {u.is_active ? "Active" : "Inactive"}
                  </span>
                </td>
                {hasPermission("users:manage") && (
                  <td className="p-3 text-right">
                    <button
                      type="button"
                      onClick={() => toggleActiveMutation.mutate({ id: u.id, active: u.is_active })}
                      className="btn-secondary py-1 px-2.5 text-xs"
                    >
                      {u.is_active ? "Deactivate" : "Activate"}
                    </button>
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
