import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { NotificationsPage } from "../../src/pages/NotificationsPage";

vi.mock("../../src/hooks/useAuth", () => ({
  useAuth: () => ({ hasPermission: () => true }),
}));

vi.mock("../../src/api/client", () => ({
  apiClient: {
    get: vi.fn().mockResolvedValue({
      data: { results: [{ id: 1, title: "Low Stock SKU-1", message: "5 left", severity: "warning", is_read: false, created_at: "2026-12-01" }] },
    }),
  },
}));

describe("NotificationsFlow", () => {
  it("displays unread alerts with Mark Read action", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <NotificationsPage />
      </QueryClientProvider>
    );
    await waitFor(() => expect(screen.getByText("Low Stock SKU-1")).toBeInTheDocument());
    expect(screen.getByRole("button", { name: /Mark Read/i })).toBeInTheDocument();
  });
});
