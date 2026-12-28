import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { DataManagementPage } from "../../src/pages/DataManagementPage";

vi.mock("../../src/hooks/useAuth", () => ({
  useAuth: () => ({ hasPermission: () => true }),
}));

vi.mock("../../src/api/client", () => ({
  apiClient: {
    get: vi.fn().mockResolvedValue({ data: { results: [] } }),
    post: vi.fn(),
  },
}));

describe("DataManagementFlow", () => {
  it("renders upload controls and import history table", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <DataManagementPage />
      </QueryClientProvider>
    );
    await waitFor(() => expect(screen.getByText("Import History")).toBeInTheDocument());
    expect(screen.getByRole("button", { name: /Import Dataset/i })).toBeInTheDocument();
  });
});
