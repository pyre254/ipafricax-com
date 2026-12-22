import { createServerFn } from "@tanstack/react-start";
import { createClient } from "@supabase/supabase-js";
import type { Database } from "@/integrations/supabase/types";
import { missingMarketplaceRuntimeNames } from "@/lib/marketplace-runtime";

export const publicMarketplace = createServerFn({ method: "GET" }).handler(async () => {
  const missing = missingMarketplaceRuntimeNames(process.env);
  if (missing.length > 0) {
    // Private server logs contain allowlisted names only, never setting values.
    console.error("Marketplace runtime configuration missing: " + missing.join(", "));
    throw new Error("Marketplace unavailable.");
  }

  const url = process.env["SUPABASE_URL"]!;
  const key = process.env["SUPABASE_PUBLISHABLE_KEY"]!;
  try {
    const client = createClient<Database>(url, key, {
      auth: { persistSession: false, autoRefreshToken: false },
      global: {
        fetch: (input, init) => {
          const headers = new Headers(init?.headers);
          if (key.startsWith("sb_") && headers.get("Authorization") === `Bearer ${key}`) {
            headers.delete("Authorization");
          }
          headers.set("apikey", key);
          return fetch(input, { ...init, headers });
        },
      },
    });
    const { data, error } = await client
      .from("ip_listings")
      .select("id,title,ip_type,abstract,cover_image_url,asking_price,currency,jurisdictions,industry_tags,license_types,verification_status,ai_readiness_score")
      .eq("status", "active")
      .order("created_at", { ascending: false })
      .limit(500);
    if (error) throw error;
    return data ?? [];
  } catch {
    // Do not copy backend errors or connection values into logs or the response.
    console.error("Marketplace read failed after required runtime names were found.");
    throw new Error("Could not load active marketplace listings.");
  }
});
