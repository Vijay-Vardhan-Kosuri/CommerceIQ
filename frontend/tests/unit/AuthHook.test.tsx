import { describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import { AuthProvider, useAuth } from "../../src/hooks/useAuth";

vi.mock("../../src/api/client", () => ({
  apiClient: {
    get: vi.fn().mockResolvedValue({
      data: {
        id: 1,
        email: "viewer@test.local",
        full_name: "Viewer",
        roles: [{ id: 1, name: "Viewer", slug: "viewer", hierarchy_level: 10 }],
        permissions: ["dashboard:view"],
      },
    }),
    post: vi.fn(),
  },
}));

function Probe() {
  const { user, loading, hasPermission } = useAuth();
  if (loading) return <span>loading</span>;
  return (
    <div>
      <span>{user?.email || "anon"}</span>
      <span>{hasPermission("dashboard:view") ? "can-view" : "no-view"}</span>
      <span>{hasPermission("users:manage") ? "can-users" : "no-users"}</span>
    </div>
  );
}

describe("useAuth", () => {
  it("evaluates permissions from user profile", async () => {
    localStorage.setItem("access_token", "tok");
    render(
      <AuthProvider>
        <Probe />
      </AuthProvider>
    );
    await waitFor(() => expect(screen.getByText("viewer@test.local")).toBeInTheDocument());
    expect(screen.getByText("can-view")).toBeInTheDocument();
    expect(screen.getByText("no-users")).toBeInTheDocument();
    localStorage.clear();
  });
});
