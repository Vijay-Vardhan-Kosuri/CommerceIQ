import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { SalesAnalyticsPage } from "../../src/pages/SalesAnalyticsPage";

vi.mock("../../src/hooks/useAuth", () => ({
  useAuth: () => ({ hasPermission: () => true }),
}));

vi.mock("../../src/api/client", () => ({
  apiClient: {
    get: vi.fn().mockResolvedValue({
      data: {
        summary: {
          gross_sales: 10000,
          net_sales: 9200,
          discounts: 500,
          refunds: 300,
          returns_units: 4,
          gross_profit: 4500,
          profit_margin_pct: 48.9,
          revenue_growth_pct: 5.2,
        },
        series: [],
      },
    }),
  },
  downloadBlob: vi.fn(),
}));

describe("SalesAnalyticsPage", () => {
  it("renders sales summary KPIs", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <SalesAnalyticsPage />
      </QueryClientProvider>
    );
    await waitFor(() => expect(screen.getByText("$9,200")).toBeInTheDocument());
  });
});
