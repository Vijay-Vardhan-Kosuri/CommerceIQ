import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { InventoryPage } from "../../src/pages/InventoryPage";

vi.mock("../../src/hooks/useAuth", () => ({
  useAuth: () => ({ hasPermission: () => true }),
}));

vi.mock("../../src/api/client", () => ({
  apiClient: {
    get: vi.fn().mockResolvedValue({
      data: {
        summary: { total_skus: 1, total_units_on_hand: 10, low_stock_count: 1, out_of_stock_count: 0 },
        items: [
          {
            inventory_id: 1,
            sku: "SKU-LOW",
            name: "Low Item",
            available_quantity: 5,
            reorder_point: 15,
            predicted_30d_demand: 20,
            days_of_inventory_remaining: 7.5,
            recommended_reorder_qty: 20,
            stock_status: "low_stock",
          },
        ],
      },
    }),
  },
}));

describe("InventoryPage", () => {
  it("renders inventory status and restock button", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <InventoryPage />
      </QueryClientProvider>
    );
    await waitFor(() => expect(screen.getByText("Low Item")).toBeInTheDocument());
    expect(screen.getByRole("button", { name: /Restock/i })).toBeInTheDocument();
  });
});
