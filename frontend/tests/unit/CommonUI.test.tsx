import { describe, expect, it, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { ConfirmDialog, EmptyState, ErrorState, KpiCard, LoadingState } from "../../src/components/CommonUI";

describe("CommonUI components", () => {
  it("renders KpiCard and LoadingState", () => {
    render(
      <div>
        <KpiCard label="Total Revenue" value="$12,500" delta={8.4} />
        <LoadingState message="Fetching..." />
      </div>
    );
    expect(screen.getByText("Total Revenue")).toBeInTheDocument();
    expect(screen.getByText("$12,500")).toBeInTheDocument();
    expect(screen.getByText("+8.4%")).toBeInTheDocument();
    expect(screen.getByText("Fetching...")).toBeInTheDocument();
  });

  it("invokes ConfirmDialog callbacks and ErrorState retry", () => {
    const onConfirm = vi.fn();
    const onCancel = vi.fn();
    const onRetry = vi.fn();
    render(
      <div>
        <ErrorState message="Load failed" onRetry={onRetry} />
        <EmptyState title="Nothing here" description="No items" />
        <ConfirmDialog open title="Delete?" message="Sure?" onConfirm={onConfirm} onCancel={onCancel} />
      </div>
    );
    fireEvent.click(screen.getByText("Retry"));
    fireEvent.click(screen.getByText("Confirm"));
    fireEvent.click(screen.getByText("Cancel"));
    expect(onRetry).toHaveBeenCalledTimes(1);
    expect(onConfirm).toHaveBeenCalledTimes(1);
    expect(onCancel).toHaveBeenCalledTimes(1);
  });
});
