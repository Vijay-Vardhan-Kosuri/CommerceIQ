import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { ReportsPage } from "../../src/pages/ReportsPage";

vi.mock("../../src/hooks/useAuth", () => ({
  useAuth: () => ({ hasPermission: () => true }),
}));

vi.mock("../../src/api/client", () => ({
  apiClient: {
    get: vi.fn().mockResolvedValue({
      data: { results: [{ id: 1, name: "Weekly Sales", report_type: "sales", created_by_email: "a@b.c", schedules: [] }] },
    }),
  },
  downloadBlob: vi.fn(),
}));

describe("ReportsFlow", () => {
  it("renders saved reports and export buttons", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <ReportsPage />
      </QueryClientProvider>
    );
    await waitFor(() => expect(screen.getByText("Weekly Sales")).toBeInTheDocument());
    expect(screen.getByRole("button", { name: /PDF/i })).toBeInTheDocument();
  });
});
