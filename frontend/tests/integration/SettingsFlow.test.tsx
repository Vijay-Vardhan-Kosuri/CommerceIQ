import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { SettingsPage } from "../../src/pages/SettingsPage";

vi.mock("../../src/hooks/useAuth", () => ({
  useAuth: () => ({ hasPermission: () => true }),
}));

vi.mock("../../src/api/client", () => ({
  apiClient: {
    get: vi.fn().mockResolvedValue({ data: { name: "Acme", currency: "USD", low_stock_threshold: 15 } }),
  },
}));

describe("SettingsFlow", () => {
  it("loads business settings and renders Save button", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <SettingsPage />
      </QueryClientProvider>
    );
    await waitFor(() => expect(screen.getByDisplayValue("Acme")).toBeInTheDocument());
    expect(screen.getByRole("button", { name: /Save Settings/i })).toBeInTheDocument();
  });
});
