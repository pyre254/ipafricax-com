export const marketplaceRuntimeNames = [
  "SUPABASE_URL",
  "SUPABASE_PUBLISHABLE_KEY",
] as const;

export type MarketplaceRuntimeName = (typeof marketplaceRuntimeNames)[number];

/** Return allowlisted setting names only; never return or log environment values. */
export function missingMarketplaceRuntimeNames(
  environment: Record<string, string | undefined>,
): MarketplaceRuntimeName[] {
  return marketplaceRuntimeNames.filter((name) => !environment[name]?.trim());
}
