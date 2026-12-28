import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { ForecastingPage } from "../../src/pages/ForecastingPage";

vi.mock("../../src/hooks/useAuth", () => ({
  useAuth: () => ({ hasPermission: () => true }),
}));

vi.mock("../../src/api/client", () => ({
  apiClient: {
    get: vi.fn().mockResolvedValue({ data: { results: [], models: [] } }),
    post: vi.fn(),
  },
}));

describe("ForecastingPage", () => {
  it("renders Train & Forecast button", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <ForecastingPage />
      </QueryClientProvider>
    );
    await waitFor(() => expect(screen.getByRole("button", { name: /Train & Forecast/i })).toBeInTheDocument());
  });
});
