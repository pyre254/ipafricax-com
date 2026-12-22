"""Fail safely when required production environment names are absent.

Only fixed labels and allowlisted variable names are printed. Inventory values,
credentials, URLs embedded in malformed input, and exception traces are not logged.
"""
import os
from deployment_config import check_inventory, production_origin


def main():
    try:
        origin = production_origin(os.environ.get("APP_TEST_URL", ""))
        check_inventory(os.environ.get("PRODUCTION_ENV_INVENTORY", ""), origin,
                        os.environ.get("PRODUCTION_DEPLOYMENT_ID", ""))
    except ValueError as error:
        # Validator messages contain fixed explanations and required names only.
        print("FAIL: " + str(error))
        return 1
    except Exception:
        print("FAIL: inventory validation could not complete; input data was not logged")
        return 1
    print("PASS: all required build and runtime variable names are present in the matching inventory")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
