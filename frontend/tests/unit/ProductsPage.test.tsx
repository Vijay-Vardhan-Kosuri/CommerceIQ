import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { ProductAnalyticsPage } from "../../src/pages/ProductAnalyticsPage";

vi.mock("../../src/api/client", () => ({
  apiClient: {
    get: vi.fn().mockImplementation((url: string) => {
      if (url.includes("categories")) return Promise.resolve({ data: [] });
      return Promise.resolve({
        data: {
          products: [
            {
              product_id: 1,
              rank: 1,
              sku: "SKU-1",
              name: "Test Headphones",
              category: "Electronics",
              units_sold: 25,
              revenue: 2500,
              gross_profit: 1200,
              profit_margin_pct: 48,
              return_rate_pct: 2,
            },
          ],
        },
      });
    }),
  },
}));

describe("ProductAnalyticsPage", () => {
  it("renders ranked product rows", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <ProductAnalyticsPage />
      </QueryClientProvider>
    );
    await waitFor(() => expect(screen.getByText("Test Headphones")).toBeInTheDocument());
  });
});
