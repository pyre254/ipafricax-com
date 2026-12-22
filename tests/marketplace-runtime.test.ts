import { describe, expect, it } from "bun:test";
import { missingMarketplaceRuntimeNames } from "../src/lib/marketplace-runtime";

describe("Marketplace runtime diagnostics", () => {
  it("accepts configured runtime settings without returning their values", () => {
    const environment = {
      SUPABASE_URL: "https://configured.example",
      SUPABASE_PUBLISHABLE_KEY: "configured-secret-example",
    };
    const missing = missingMarketplaceRuntimeNames(environment);
    expect(missing).toEqual([]);
    expect(missing.join(",")).not.toContain("configured-secret-example");
    expect(missing.join(",")).not.toContain("configured.example");
  });

  it("reports both missing runtime names in stable order", () => {
    expect(missingMarketplaceRuntimeNames({})).toEqual([
      "SUPABASE_URL",
      "SUPABASE_PUBLISHABLE_KEY",
    ]);
  });

  it("treats blank settings as missing without exposing supplied content", () => {
    expect(missingMarketplaceRuntimeNames({
      SUPABASE_URL: "   ",
      SUPABASE_PUBLISHABLE_KEY: "private-value-that-must-not-be-logged",
    })).toEqual(["SUPABASE_URL"]);
  });
});
