import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { SegmentationPage } from "../../src/pages/SegmentationPage";

vi.mock("../../src/hooks/useAuth", () => ({
  useAuth: () => ({ hasPermission: () => true }),
}));

vi.mock("../../src/api/client", () => ({
  apiClient: {
    get: vi.fn().mockResolvedValue({ data: { total_segmented: 0, segments: [], assignments: [] } }),
    post: vi.fn(),
  },
  downloadBlob: vi.fn(),
}));

describe("SegmentationPage", () => {
  it("renders Run Segmentation button", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <SegmentationPage />
      </QueryClientProvider>
    );
    await waitFor(() => expect(screen.getByRole("button", { name: /Run Segmentation/i })).toBeInTheDocument());
  });
});
