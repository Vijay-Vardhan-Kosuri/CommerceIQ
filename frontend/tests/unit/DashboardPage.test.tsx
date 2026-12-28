import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { DashboardPage } from "../../src/pages/DashboardPage";

vi.mock("../../src/hooks/useAuth", () => ({
  useAuth: () => ({ hasPermission: () => true }),
}));

vi.mock("../../src/api/client", () => ({
  apiClient: {
    get: vi.fn().mockResolvedValue({
      data: {
        filters: { start_date: "2026-01-01", end_date: "2026-03-01", granularity: "daily" },
        kpis: {
          total_revenue: 45000,
          total_orders: 320,
          total_customers: 120,
          average_order_value: 140.6,
          total_products: 12,
          total_units_sold: 540,
          gross_profit: 21000,
          profit_margin_pct: 46.7,
          customer_retention_rate_pct: 62.5,
          revenue_growth_pct: 12.4,
          sales_growth_pct: 9.1,
        },
        revenue_trend: [],
        customer_acquisition_trend: [],
        top_products: [],
        top_categories: [],
        regional_sales: [],
      },
    }),
  },
  downloadBlob: vi.fn(),
}));

describe("DashboardPage", () => {
  it("displays KPI metrics from API", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <DashboardPage />
      </QueryClientProvider>
    );
    await waitFor(() => expect(screen.getByText("$45,000")).toBeInTheDocument());
    expect(screen.getByText("Executive Analytics Dashboard")).toBeInTheDocument();
  });
});
