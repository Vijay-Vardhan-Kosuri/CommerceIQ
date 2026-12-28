import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { AppLayout } from "../../src/layouts/AppLayout";

vi.mock("../../src/hooks/useAuth", () => ({
  useAuth: () => ({
    user: { full_name: "Test Viewer", business_name: "Acme", roles: [{ name: "Viewer" }] },
    logout: vi.fn(),
    hasPermission: (p: string) => ["dashboard:view", "sales:view"].includes(p),
  }),
}));

describe("AppLayout navigation", () => {
  it("shows only permitted navigation links", () => {
    render(
      <MemoryRouter>
        <AppLayout />
      </MemoryRouter>
    );
    expect(screen.getByText("Dashboard")).toBeInTheDocument();
    expect(screen.getByText("Sales Analytics")).toBeInTheDocument();
    expect(screen.queryByText("User Management")).not.toBeInTheDocument();
  });
});
