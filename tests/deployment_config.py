"""Validate non-secret production environment-name inventories."""
import json
from urllib.parse import urlsplit

REQUIRED_BUILD = ("VITE_SUPABASE_URL", "VITE_SUPABASE_PUBLISHABLE_KEY")
REQUIRED_RUNTIME = ("SUPABASE_URL", "SUPABASE_PUBLISHABLE_KEY")


def required_inventory(origin, deployment_id):
    """Build the expected names-only inventory for a specific production release."""
    if not origin or not deployment_id:
        raise ValueError("Production origin and expected deployment ID are required")
    return {
        "origin": origin,
        "deployment_id": deployment_id,
        "build": list(REQUIRED_BUILD),
        "runtime": list(REQUIRED_RUNTIME),
    }


def production_origin(value, allow_local=False):
    parsed = urlsplit(value)
    if (not parsed.hostname or parsed.username or parsed.password or parsed.query
            or parsed.fragment or parsed.path not in ("", "/")):
        raise ValueError("APP_TEST_URL must be an origin without credentials, path, or query")
    local = parsed.hostname in ("localhost", "127.0.0.1", "::1")
    if local and not allow_local:
        raise ValueError("Localhost is not production; use --allow-local for development checks")
    if parsed.scheme != "https" and not (allow_local and local and parsed.scheme == "http"):
        raise ValueError("Production requires HTTPS")
    if parsed.hostname.startswith("id-preview--"):
        raise ValueError("An editor preview is not a production deployment")
    return value.rstrip("/")


def check_inventory(raw, origin, deployment_id):
    """Accept names only, never environment values. Bind evidence to this release."""
    if not raw or not deployment_id:
        raise ValueError("Production inventory and expected deployment ID are required")
    try:
        inventory = json.loads(raw)
    except (ValueError, TypeError):
        raise ValueError("Production inventory must be valid JSON") from None
    if not isinstance(inventory, dict) or set(inventory) != {"origin", "deployment_id", "build", "runtime"}:
        raise ValueError("Production inventory has an invalid schema")
    if inventory["origin"] != origin or inventory["deployment_id"] != deployment_id:
        raise ValueError("Production inventory does not match the tested origin and release")

    missing = []
    for scope, required in (("build", REQUIRED_BUILD), ("runtime", REQUIRED_RUNTIME)):
        names = inventory[scope]
        if not isinstance(names, list) or any(not isinstance(name, str) for name in names):
            raise ValueError("Production inventory must contain lists of variable names only")
        # Reject values/maps and unknown entries, preventing accidental secret dumps.
        if any(name not in required for name in names):
            raise ValueError("Production inventory contains unexpected entries; include required names only")
        if len(set(names)) != len(names):
            raise ValueError("Production inventory must not contain duplicate variable names")
        missing.extend(name for name in required if name not in names)
    if missing:
        # Report every absent allowlisted name in one run; never include supplied values.
        raise ValueError("Missing production settings: " + ", ".join(missing))
    return True
