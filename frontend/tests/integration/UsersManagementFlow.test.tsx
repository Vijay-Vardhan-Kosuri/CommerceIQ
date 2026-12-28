import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { UsersPage } from "../../src/pages/UsersPage";

vi.mock("../../src/hooks/useAuth", () => ({
  useAuth: () => ({ hasPermission: () => true }),
}));

vi.mock("../../src/api/client", () => ({
  apiClient: {
    get: vi.fn().mockImplementation((url: string) => {
      if (url.includes("roles")) return Promise.resolve({ data: [] });
      return Promise.resolve({
        data: { results: [{ id: 1, full_name: "Alice Admin", email: "alice@ecom.local", is_active: true, roles: [{ name: "Business Admin" }] }] },
      });
    }),
  },
}));

describe("UsersManagementFlow", () => {
  it("renders user table and Add User button", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <UsersPage />
      </QueryClientProvider>
    );
    await waitFor(() => expect(screen.getByText("Alice Admin")).toBeInTheDocument());
    expect(screen.getByRole("button", { name: /Add User/i })).toBeInTheDocument();
  });
});
