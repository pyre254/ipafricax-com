"""Configure GitHub Actions with a names-only expected production inventory."""
import json
import os
from deployment_config import production_origin, required_inventory


def main():
    try:
        origin = production_origin(os.environ.get("APP_TEST_URL", ""))
        inventory = required_inventory(origin, os.environ.get("PRODUCTION_DEPLOYMENT_ID", ""))
        github_env = os.environ.get("GITHUB_ENV", "")
        if not github_env:
            raise ValueError("GITHUB_ENV is required")
        serialized = json.dumps(inventory, separators=(",", ":"))
        with open(github_env, "a", encoding="utf-8") as environment_file:
            environment_file.write("PRODUCTION_ENV_INVENTORY=" + serialized + "\n")
    except (OSError, ValueError):
        # Never log supplied values, paths, or exception details.
        print("FAIL: names-only production inventory could not be configured")
        return 1
    print("PASS: names-only production inventory configured")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
