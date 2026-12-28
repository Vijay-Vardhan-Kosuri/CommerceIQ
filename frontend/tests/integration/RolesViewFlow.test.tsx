import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { RolesPage } from "../../src/pages/RolesPage";

vi.mock("../../src/api/client", () => ({
  apiClient: {
    get: vi.fn().mockResolvedValue({
      data: [{ id: 1, name: "Data Analyst", slug: "data-analyst", hierarchy_level: 60, description: "Analyst", permissions: [{ code: "sql:execute" }] }],
    }),
  },
}));

describe("RolesViewFlow", () => {
  it("renders role cards and permission badges", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <RolesPage />
      </QueryClientProvider>
    );
    await waitFor(() => expect(screen.getByText("Data Analyst")).toBeInTheDocument());
    expect(screen.getByText("sql:execute")).toBeInTheDocument();
  });
});
