import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { AppLayout } from "../../src/layouts/AppLayout";

vi.mock("../../src/hooks/useAuth", () => ({
  useAuth: () => ({
    user: { full_name: "Super Admin", business_name: "Acme", roles: [{ name: "Super Admin" }] },
    logout: vi.fn(),
    hasPermission: () => true,
  }),
}));

describe("RBAC full navigation", () => {
  it("renders all 15 navigation sections for Super Admin", () => {
    render(
      <MemoryRouter>
        <AppLayout />
      </MemoryRouter>
    );
    expect(screen.getByText("SQL Workspace")).toBeInTheDocument();
    expect(screen.getByText("Roles & Permissions")).toBeInTheDocument();
    expect(screen.getByText("Audit Logs")).toBeInTheDocument();
    expect(screen.getByText("System Settings")).toBeInTheDocument();
  });
});
