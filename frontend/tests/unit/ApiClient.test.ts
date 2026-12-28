import { describe, expect, it } from "vitest";
import { apiClient } from "../../src/api/client";

describe("apiClient", () => {
  it("is configured with JSON headers", () => {
    expect(apiClient.defaults.headers["Content-Type"]).toBe("application/json");
  });
});
