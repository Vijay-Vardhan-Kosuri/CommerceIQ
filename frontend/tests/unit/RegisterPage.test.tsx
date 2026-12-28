import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { RegisterPage } from "../../src/pages/RegisterPage";

vi.mock("../../src/hooks/useAuth", () => ({
  useAuth: () => ({ register: vi.fn() }),
}));

describe("RegisterPage", () => {
  it("renders registration form", () => {
    render(
      <MemoryRouter>
        <RegisterPage />
      </MemoryRouter>
    );
    expect(screen.getByText("Create Workspace Account")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Register" })).toBeInTheDocument();
  });
});
