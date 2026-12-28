import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { SqlWorkspacePage } from "../../src/pages/SqlWorkspacePage";

vi.mock("../../src/hooks/useAuth", () => ({
  useAuth: () => ({ hasPermission: () => true }),
}));

vi.mock("../../src/api/client", () => ({
  apiClient: {
    get: vi.fn().mockResolvedValue({ data: [] }),
    post: vi.fn(),
  },
  downloadBlob: vi.fn(),
}));

describe("SqlWorkspacePage", () => {
  it("renders SQL editor and Execute Query button", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <SqlWorkspacePage />
      </QueryClientProvider>
    );
    await waitFor(() => expect(screen.getByLabelText("SQL Query Editor")).toBeInTheDocument());
    expect(screen.getByRole("button", { name: /Execute Query/i })).toBeInTheDocument();
  });
});
