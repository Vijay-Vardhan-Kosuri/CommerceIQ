import { describe, expect, it, vi } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { LoginPage } from "../../src/pages/LoginPage";

const mockLogin = vi.fn().mockResolvedValue(undefined);
vi.mock("../../src/hooks/useAuth", () => ({
  useAuth: () => ({ login: mockLogin }),
}));

describe("LoginPage", () => {
  it("validates fields and submits credentials", async () => {
    render(
      <MemoryRouter>
        <LoginPage />
      </MemoryRouter>
    );
    fireEvent.change(screen.getByLabelText("Email Address"), { target: { value: "admin@ecom.local" } });
    fireEvent.change(screen.getByLabelText("Password"), { target: { value: "DemoPass123!" } });
    fireEvent.click(screen.getByRole("button", { name: "Sign In" }));
    await waitFor(() => expect(mockLogin).toHaveBeenCalledWith("admin@ecom.local", "DemoPass123!"));
  });
});
